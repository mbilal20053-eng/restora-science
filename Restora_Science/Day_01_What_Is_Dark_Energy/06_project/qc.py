"""Quality control on the exported files. Every value written to 08_final/qc/qc_results.json is measured here."""
import json
import re
import subprocess

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

from config import AUDIO, CAPS, DURATION, FINAL, FPS, H, OUTPUT, PROJECT, SCRIPT, THUMB, W, ff

QC = FINAL / "qc"
checks = []


def check(name, ok, detail):
    checks.append({"check": name, "pass": bool(ok), "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail), flush=True)


def run(args, tool="ffmpeg", cwd=None):
    return subprocess.run([ff(tool), "-hide_banner", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)


def probe():
    r = run(["-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", str(OUTPUT)], "ffprobe")
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next(s for s in j["streams"] if s["codec_type"] == "audio")
    info = {"duration_s": float(j["format"]["duration"]), "size_bytes": int(j["format"]["size"]), "video_codec": v["codec_name"], "profile": v["profile"],
            "width": v["width"], "height": v["height"], "r_frame_rate": v["r_frame_rate"], "avg_frame_rate": v["avg_frame_rate"], "pix_fmt": v["pix_fmt"],
            "frames": int(v["nb_read_frames"]), "video_kbps": round(int(v["bit_rate"]) / 1000), "colour_space": v.get("color_space"),
            "audio_codec": a["codec_name"], "sample_rate": int(a["sample_rate"]), "channels": a["channels"], "audio_kbps": round(int(a["bit_rate"]) / 1000),
            "audio_duration_s": float(a["duration"])}
    check("Resolution 1080x1920", (info["width"], info["height"]) == (W, H), f"{info['width']}x{info['height']}")
    check("30 fps constant", info["r_frame_rate"] == info["avg_frame_rate"] == "30/1" and info["frames"] == round(info["duration_s"] * FPS),
          f"r={info['r_frame_rate']} avg={info['avg_frame_rate']} frames={info['frames']}")
    check("Duration 53-57 s", 53 <= info["duration_s"] <= 57, f"{info['duration_s']:.3f} s")
    check("H.264 High yuv420p", info["video_codec"] == "h264" and info["profile"] == "High" and info["pix_fmt"] == "yuv420p",
          f"{info['video_codec']} {info['profile']} {info['pix_fmt']}")
    check("AAC 48 kHz stereo", info["audio_codec"] == "aac" and info["sample_rate"] == 48000 and info["channels"] == 2,
          f"{info['audio_codec']} {info['sample_rate']} Hz {info['channels']} ch {info['audio_kbps']} kb/s (encoder target 192)")
    data = OUTPUT.read_bytes()
    check("Fast start (index before media)", 0 <= data.find(b"moov") < data.find(b"mdat"), "moov atom precedes mdat")
    return info


def detectors():
    r = run(["-v", "error", "-xerror", "-i", str(OUTPUT), "-f", "null", "-"])
    check("Full decode without errors", r.returncode == 0 and not r.stderr.strip(), r.stderr.strip()[:200] or "no errors")
    log = run(["-i", str(OUTPUT), "-vf", "blackdetect=d=0.05:pix_th=0.06:pic_th=0.98,freezedetect=n=-60dB:d=0.5",
               "-af", "silencedetect=noise=-50dB:d=1.0", "-f", "null", "-"]).stderr
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    frozen = list(zip([float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)], [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", log)]))
    silent = list(zip([float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)], [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", log)]))
    check("No unintended black frames", all(b <= 0.6 or a >= DURATION - 1.1 for a, b in black), f"black intervals (intended fades only): {black}")
    check("No frozen picture", not frozen, f"freeze detections (>=0.5 s): {frozen}")
    check("No audio dropouts", not silent, f"silences below -50 dB for >=1 s: {silent}")
    return {"black": black, "freeze": frozen, "silence": silent}


def loudness():
    log = run(["-i", str(OUTPUT), "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    t = log[log.rindex("Summary:"):]
    m = {"integrated_lufs": float(re.search(r"I:\s+(-?[\d.]+) LUFS", t).group(1)), "lra_lu": float(re.search(r"LRA:\s+(-?[\d.]+) LU", t).group(1)),
         "true_peak_dbtp": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", t).group(1))}
    pcm = QC / "_a.wav"
    run(["-y", "-i", str(OUTPUT), "-vn", "-c:a", "pcm_f32le", str(pcm)])
    a, _ = sf.read(pcm)
    pcm.unlink()
    m["samples_at_full_scale"] = int((np.abs(a) >= 0.999).sum())
    check("Loudness about -14 LUFS", abs(m["integrated_lufs"] + 14) <= 1.0, f"{m['integrated_lufs']} LUFS, LRA {m['lra_lu']} LU")
    check("True peak <= -1.0 dBTP, no clipping", m["true_peak_dbtp"] <= -1.0 and m["samples_at_full_scale"] == 0,
          f"{m['true_peak_dbtp']} dBTP, {m['samples_at_full_scale']} full-scale samples")
    return m


def captions():
    srt = (CAPS / "subtitles.srt").read_text(encoding="utf-8").strip().split("\n\n")
    cues = []
    for block in srt:
        lines = block.split("\n")
        a, b = [sum(float(x) * m for x, m in zip(s.replace(",", ".").split(":"), (3600, 60, 1))) for s in lines[1].split(" --> ")]
        cues.append((a, b, " ".join(lines[2:])))
    clean = (SCRIPT / "narration_clean.txt").read_text(encoding="utf-8").split()
    check("Caption words identical to clean script", " ".join(c[2] for c in cues).split() == clean, f"{len(clean)} script words")
    counts = [len(c[2].split()) for c in cues]
    check("3-5 words per caption", all(3 <= n <= 5 for n in counts), f"{len(cues)} cues, {min(counts)}-{max(counts)} words")
    check("Cues ordered, no overlap", all(a < b for a, b, _ in cues) and all(cues[i][1] <= cues[i + 1][0] + 1e-3 for i in range(len(cues) - 1)), "")
    words = len(clean)
    check("Script length 95-105 words", 95 <= words <= 105, f"{words} words")
    # render each caption alone on black with the same subtitle file to measure where it lands
    boxes = []
    for a, b, text in cues:
        mid = (a + b) / 2
        png = QC / "_cap.png"
        r = run(["-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={DURATION}", "-vf", "format=rgb24,ass=subtitles.ass:fontsdir=../06_project/fonts",
                 "-ss", f"{mid:.3f}", "-frames:v", "1", str(png)], cwd=CAPS)
        g = np.asarray(Image.open(png).convert("L"))
        ys, xs = np.where(g > 150)                       # the bright text itself
        boxes.append((int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None)
        png.unlink()
    ok = [b for b in boxes if b]
    left, top, right, bottom = min(b[0] for b in ok), min(b[1] for b in ok), max(b[2] for b in ok), max(b[3] for b in ok)
    check("Every caption renders", len(ok) == len(cues), f"{len(ok)}/{len(cues)}")
    check("Side margins at least 100 px", left >= 100 and right <= W - 100, f"text spans x={left}..{right} of {W}")
    check("Captions within lower-middle zone (about 62-72%)", top >= 0.60 * H and bottom <= 0.735 * H,
          f"text spans y={top}..{bottom} = {top / H:.1%}..{bottom / H:.1%}")
    return {"cues": len(cues), "bbox": [left, top, right, bottom]}, cues


def pacing():
    p = json.load(open(PROJECT / "shot_plan.json", encoding="utf-8"))["shots"]
    d = [s["seconds"] for s in p]
    check("14-16 distinct images, none repeated", 14 <= len(p) <= 16 and len({s["file"] for s in p}) == len(p), f"{len(p)} shots")
    check("New visual every 3-4 s", all(3.0 <= x <= 4.0 for x in d), f"shot lengths {min(d):.2f}-{max(d):.2f} s, mean {np.mean(d):.2f} s")
    return p


def grab(t):
    png = QC / "_f.png"
    run(["-y", "-ss", f"{max(0.0, t - 0.4 / FPS):.3f}", "-i", str(OUTPUT), "-frames:v", "1", str(png)])
    im = Image.open(png).convert("RGB")
    im.load()
    png.unlink()
    return im


def sheet(times, name, cols, scale=360):
    font = ImageFont.truetype("segoeui.ttf", 16)
    th = scale * H // W
    rows = (len(times) + cols - 1) // cols
    out = Image.new("RGB", (cols * (scale + 6), rows * (th + 6)), (200, 0, 200))
    for i, (t, label) in enumerate(times):
        im = grab(t).resize((scale, th), Image.LANCZOS)
        ImageDraw.Draw(im).text((6, 4), label, font=font, fill=(255, 235, 0))
        out.paste(im, ((i % cols) * (scale + 6), (i // cols) * (th + 6)))
    out.save(QC / name, quality=90)


def files():
    need = ["08_final/" + OUTPUT.name, "07_thumbnail/thumbnail_1280x720.png", "07_thumbnail/shorts_cover_9x16.png", "02_script/narration_clean.txt",
            "05_captions/subtitles.srt", "05_captions/subtitles.ass", "04_audio/voice_raw.wav", "04_audio/voice_master.wav", "04_audio/ambient_bed.wav",
            "04_audio/final_mix.wav", "06_project/render.py"]
    root = FINAL.parent
    missing = [n for n in need if not (root / n).is_file()]
    check("Media deliverables exist", not missing, missing or f"{len(need)} files")
    t = Image.open(THUMB / "thumbnail_1280x720.png")
    s = (THUMB / "thumbnail_1280x720.png").stat().st_size
    check("Thumbnail 1280x720 under 2 MB", t.size == (1280, 720) and s < 2_000_000, f"{t.size}, {s / 1e6:.2f} MB")
    c = Image.open(THUMB / "shorts_cover_9x16.png")
    check("Shorts cover 1080x1920", c.size == (W, H), f"{c.size}, {(THUMB / 'shorts_cover_9x16.png').stat().st_size / 1e6:.2f} MB")


def main():
    QC.mkdir(parents=True, exist_ok=True)
    res = {"format": probe(), "detectors": detectors(), "loudness": loudness()}
    res["captions"], cues = captions()
    shots = pacing()
    files()
    keys = [0, 3, 10, 20, 30, 40, 50, DURATION - 1.0, DURATION - 1 / FPS]
    sheet([(t, f"{t:.2f} s") for t in keys], "keyframes.jpg", 5)
    sheet([((a + b) / 2, f"cue {i + 1}  {(a + b) / 2:.1f} s") for i, (a, b, _) in enumerate(cues)], "caption_frames.jpg", 7, 300)
    sheet([(s["start_s"], f"change {s['shot']}  {s['start_s']:.2f} s") for s in shots[1:]], "crossfades.jpg", 7, 270)
    a = json.load(open(AUDIO / "audio_report.json", encoding="utf-8"))
    check("Narration about 110 words a minute", 100 <= a["wpm_including_pauses"] <= 120, f"{a['wpm_including_pauses']} wpm including pauses")
    check("Pauses 0.4-0.8 s", all(0.4 <= g <= 0.8 for g in a["pauses_s"]), f"{min(a['pauses_s'])}-{max(a['pauses_s'])} s")
    check("Ambient bed 28-32 dB below voice", -32 <= a["bed_relative_to_voice_db"] <= -28, f"{a['bed_relative_to_voice_db']} dB (loudness difference)")
    res["checks"] = checks
    json.dump(res, open(QC / "qc_results.json", "w", encoding="utf-8"), indent=1)
    print(f"\n{sum(c['pass'] for c in checks)}/{len(checks)} checks passed")


if __name__ == "__main__":
    main()
