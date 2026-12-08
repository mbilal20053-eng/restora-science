"""Automated quality control of the finished film. Every result written here comes from a check actually run.

Usage: python qa.py            writes Editing/qa/qa_results.json and inspection contact sheets
"""
import difflib
import json
import re
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import ASSETS, EDIT, FINAL, VOICE, ff

BASENAME = "RestoraScience_The_Dark_Universe"
QA = EDIT / "qa"
FILM = FINAL / f"{BASENAME}_1080p.mp4"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def seconds(ts):
    h, m, s = ts.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    QA.mkdir(exist_ok=True)
    res = {}
    edls = [json.load(open(EDIT / "chapter_projects" / f"chapter_{n:02d}.json", encoding="utf-8")) for n in range(1, 13)]
    shots = []
    for e in edls:
        for s in e["shots"]:
            shots.append({**s, "t0": e["offset_seconds"] + s["start"] / 30, "t1": e["offset_seconds"] + s["end"] / 30, "ch": e["chapter"]})
    joins = [e["offset_seconds"] for e in edls] + [edls[-1]["offset_seconds"] + edls[-1]["frames"] / 30]

    def at(t):
        return next((f"ch{s['ch']} {s['kind']} {s.get('asset', s.get('name', ''))}" for s in shots if s["t0"] <= t < s["t1"]), "?")

    print("1/7 container and streams", flush=True)
    p = json.loads(run([ff("ffprobe"), "-v", "error", "-show_format", "-show_streams", "-show_chapters", "-of", "json", str(FILM)]).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    a = next(s for s in p["streams"] if s["codec_type"] == "audio")
    res["format"] = {"duration_s": float(p["format"]["duration"]), "size_bytes": int(p["format"]["size"]), "video": v["codec_name"], "profile": v.get("profile"),
                     "width": v["width"], "height": v["height"], "fps": v["avg_frame_rate"], "pix_fmt": v["pix_fmt"], "frames": int(v["nb_frames"]),
                     "video_duration_s": float(v["duration"]), "audio": a["codec_name"], "sample_rate": a["sample_rate"], "channels": a["channels"],
                     "audio_duration_s": float(a["duration"]), "chapters": [c["tags"]["title"] for c in p["chapters"]]}

    print("2/7 full decode, black and frozen frame detection (reads every frame)", flush=True)
    r = run([ff(), "-hide_banner", "-nostats", "-xerror", "-i", str(FILM), "-map", "0:v:0",
             "-vf", "scale=480:270,blackdetect=d=0.5:pix_th=0.06:pic_th=0.995,freezedetect=n=-60dB:d=2", "-f", "null", "-"])
    log = r.stderr
    blacks = [(float(x), float(y)) for x, y in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    fs = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    fd = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", log)]
    res["decode_video"] = {"exit_code": r.returncode, "error_lines": [l for l in log.splitlines() if re.search(r"error|corrupt|invalid", l, re.I)][:20]}
    res["black_segments"] = [{"start": s, "end": e, "near_chapter_boundary": any(abs(s - j) < 3 or abs(e - j) < 3 for j in joins), "shot": at(s)} for s, e in blacks]
    res["frozen_segments"] = [{"start": s, "duration": fd[i] if i < len(fd) else None, "shot": at(s)} for i, s in enumerate(fs)]

    print("3/7 audio decode, loudness, true peak, silences", flush=True)
    r = run([ff(), "-hide_banner", "-nostats", "-i", str(FILM), "-map", "0:a:0", "-af", "silencedetect=noise=-55dB:d=2,ebur128=peak=true", "-f", "null", "-"])
    log = r.stderr
    summ = log[log.rfind("Summary:"):]
    res["audio"] = {"exit_code": r.returncode,
                    "integrated_lufs": float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1)),
                    "loudness_range_lu": float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1)),
                    "true_peak_dbfs": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1)),
                    "silences_over_2s": [(float(s), float(e)) for s, e in zip(re.findall(r"silence_start: (-?[\d.]+)", log), re.findall(r"silence_end: ([\d.]+)", log))]}

    print("4/7 subtitle files", flush=True)
    srt = (FINAL / f"{BASENAME}.srt").read_text(encoding="utf-8").strip().split("\n\n")
    cues = []
    for block in srt:
        ln = block.split("\n")
        s, e = ln[1].split(" --> ")
        cues.append((seconds(s), seconds(e), ln[2:]))
    vtt = (FINAL / f"{BASENAME}.vtt").read_text(encoding="utf-8")
    cps = [len(" ".join(t)) / (e - s) for s, e, t in cues]
    res["subtitles"] = {"cues": len(cues), "overlaps": sum(a[1] > b[0] for a, b in zip(cues, cues[1:])), "non_positive": sum(e <= s for s, e, _ in cues),
                        "past_end": sum(e > res["format"]["duration_s"] for _, e, _ in cues), "over_two_lines": sum(len(t) > 2 for *_, t in cues),
                        "longest_line": max(len(l) for *_, t in cues for l in t), "median_chars_per_second": round(float(np.median(cps)), 1),
                        "cues_over_21_cps": sum(c > 21 for c in cps), "vtt_cues": vtt.count(" --> ")}

    print("5/7 independent subtitle timing check on the final audio", flush=True)
    from faster_whisper import WhisperModel
    from subs import norm_words
    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    dur = res["format"]["duration_s"]
    offsets, windows = [], []
    for k, frac in enumerate(np.linspace(0.02, 0.97, 16)):
        t0 = float(frac * dur)
        wav = QA / "window.wav"
        run([ff(), "-y", "-v", "error", "-ss", f"{t0:.2f}", "-t", "40", "-i", str(FILM), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
        import soundfile as sf
        x, _ = sf.read(wav, dtype="float32")
        segs, _ = model.transcribe(x, language="en", beam_size=2, word_timestamps=True)
        heard = [(w, t0 + wd.start) for s in segs for wd in s.words for w in norm_words(wd.word)]
        ref = [(w, c[0], i) for c in cues if t0 + 1 < c[0] < t0 + 37 for i, w in enumerate(norm_words(" ".join(c[2])))]
        sm = difflib.SequenceMatcher(None, [r[0] for r in ref], [h[0] for h in heard], autojunk=False)
        local = []
        for b in sm.get_matching_blocks():
            for d in range(b.size):
                if ref[b.a + d][2] == 0:               # first word of a cue
                    local.append(heard[b.b + d][1] - ref[b.a + d][1])
        offsets += local
        windows.append({"at_s": round(t0), "cue_starts_checked": len(local), "median_abs_offset_s": round(float(np.median(np.abs(local))), 3) if local else None})
    (QA / "window.wav").unlink(missing_ok=True)
    res["subtitle_timing"] = {"windows": windows, "cue_starts_checked": len(offsets), "median_abs_offset_s": round(float(np.median(np.abs(offsets))), 3),
                              "p95_abs_offset_s": round(float(np.percentile(np.abs(offsets), 95)), 3)}

    print("6/7 visual reuse and near-duplicates", flush=True)
    used = [s for s in shots if s["kind"] in ("image", "video", "diagram")]
    ids = [s.get("asset", s.get("name")) for s in used]
    hashes = []
    for s in used:
        if s["kind"] == "image":
            im = Image.open(s["file"]).convert("L")
        elif s["kind"] == "video":
            out = QA / "h.png"
            run([ff(), "-y", "-v", "error", "-ss", "2", "-i", s["file"], "-frames:v", "1", str(out)])
            im = Image.open(out).convert("L")
        else:
            continue
        g = np.asarray(im.resize((17, 16), Image.LANCZOS), np.int16)
        small = np.asarray(im.resize((32, 32), Image.LANCZOS), np.float32)
        hashes.append((s.get("asset"), (g[:, 1:] > g[:, :-1]).ravel(), (small - small.mean()) / (small.std() + 1e-6), s["ch"]))
    (QA / "h.png").unlink(missing_ok=True)
    near = []
    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            ham = int((hashes[i][1] != hashes[j][1]).sum())
            corr = float((hashes[i][2] * hashes[j][2]).mean())
            if corr > 0.93 or (ham < 28 and corr > 0.8):
                near.append({"a": hashes[i][0], "b": hashes[j][0], "hash_bits_differing": ham, "correlation": round(corr, 3), "chapters": [hashes[i][3], hashes[j][3]]})
    lens = [s["t1"] - s["t0"] for s in used]
    res["visuals"] = {"shots": len(used), "unique": len(set(ids)), "repeated_ids": sorted({str(i) for i in ids if ids.count(i) > 1}),
                      "images": sum(s["kind"] == "image" for s in used), "videos": sum(s["kind"] == "video" for s in used),
                      "diagrams": sum(s["kind"] == "diagram" for s in used), "near_duplicate_pairs": near,
                      "mean_seconds": round(float(np.mean(lens)), 1), "min_seconds": round(min(lens), 1), "max_seconds": round(max(lens), 1)}

    print("7/7 inspection contact sheets from the final file", flush=True)
    times = []
    for e in edls:
        o = e["offset_seconds"]
        card = next(s for s in e["shots"] if s["kind"] == "card")
        times.append(o + (card["start"] + card["end"]) / 60)
    for s in shots:
        if s["kind"] in ("image", "video", "diagram"):
            times.append(s["t0"] + (s["t1"] - s["t0"]) * 0.6)
    times += [6.0, 16.0, joins[-1] - 6.0] + [j - 0.5 for j in joins[1:-1]]
    times = sorted(times)
    cap = cv2.VideoCapture(str(FILM))
    font = ImageFont.truetype("segoeui.ttf", 13)
    thumbs = []
    for t in times:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * 30))
        ok, fr = cap.read()
        if not ok:
            res.setdefault("unreadable_sample_times", []).append(t)
            continue
        im = Image.fromarray(cv2.cvtColor(cv2.resize(fr, (384, 216), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(im)
        label = f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}  {at(t)}"
        d.rectangle([0, 198, 384, 216], fill=(0, 0, 0))
        d.text((4, 197), label, fill=(255, 235, 0), font=font)
        thumbs.append(im)
    cap.release()
    for k in range(0, len(thumbs), 25):
        sheet = Image.new("RGB", (1940, 1100), (255, 255, 255))
        for i, im in enumerate(thumbs[k:k + 25]):
            sheet.paste(im, ((i % 5) * 388, (i // 5) * 220))
        sheet.save(QA / f"inspect_{k // 25 + 1:02d}.jpg", quality=85)
    res["inspection"] = {"frames_sampled": len(thumbs), "sheets": len(range(0, len(thumbs), 25))}
    json.dump(res, open(QA / "qa_results.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: res[k] for k in ("format", "decode_video", "audio", "subtitles", "subtitle_timing")}, indent=1)[:5000])
    print("black:", len(res["black_segments"]), "off-boundary:", [b for b in res["black_segments"] if not b["near_chapter_boundary"]])
    print("frozen:", len(res["frozen_segments"]), res["frozen_segments"][:30])
    print("visuals:", json.dumps(res["visuals"])[:3000])


if __name__ == "__main__":
    main()
