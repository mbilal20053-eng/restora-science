"""Word-level timing from the mastered voice (faster-whisper), aligned to the clean script.

The on-screen words always come from the script; speech recognition supplies only the timing.
Outputs: 05_captions/subtitles.srt, subtitles.ass, alignment.json
"""
import difflib
import json
import os
import re

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

os.environ.setdefault("HF_HUB_OFFLINE", "1")
from faster_whisper import WhisperModel  # noqa: E402
from PIL import ImageFont  # noqa: E402

from config import AUDIO, CAPS, DURATION, FONT_DIR, H, LINES, SCRIPT, TEXT, W  # noqa: E402

FONT_SIZE = 120             # ASS size = libass line height; gives a 78 px em (measured cap height 55 px)
EM_PX = 78
CENTRE_Y = 1286             # 67 % down the frame
MAX_LINE_PX = 840           # leaves at least 120 px each side


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def recognise(timing):
    """Recognise one sentence at a time: more reliable word times than a single pass over a 55 s file."""
    audio, sr = sf.read(AUDIO / "voice_master.wav", dtype="float32")
    model = WhisperModel("small.en", device="cpu", compute_type="int8")
    pad, out = 0.5, []
    for t in timing:
        a0 = max(0.0, t["start"] - 0.15)
        x = audio[int(a0 * sr):int((t["end"] + 0.25) * sr)]
        x = resample_poly(x, 1, sr // 16000).astype("float32")
        x = np.concatenate([np.zeros(int(pad * 16000), np.float32), x, np.zeros(int(pad * 16000), np.float32)])
        segments, _ = model.transcribe(x, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        for s in segments:
            for w in s.words:
                parts = re.findall(r"\d+|%|[A-Za-z']+", w.word.replace("’", "'"))
                parts = ["percent" if p == "%" else p for p in parts]
                span = (w.end - w.start) / max(1, len(parts))
                for i, p in enumerate(parts):
                    st = float(w.start + i * span - pad + a0)
                    out.append({"w": p, "start": st, "end": float(st + span), "p": float(w.probability)})
    return out


def align(heard, timing):
    script = []
    for li, (_, chunked) in enumerate(LINES):
        for ci, chunk in enumerate(chunked.split("|")):
            for w in chunk.split():
                script.append({"w": w, "line": li, "chunk": (li, ci)})
    a = [norm(x["w"]) for x in script]
    b = [norm(x["w"]) for x in heard]
    matched = 0
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            h = heard[blk.b + k]
            script[blk.a + k].update(start=h["start"], end=h["end"], matched=True)
            matched += 1
    for i, x in enumerate(script):           # interpolate any word the recogniser spelled differently
        t = timing[x["line"]]
        if "start" not in x:
            prev = next((script[j]["end"] for j in range(i - 1, -1, -1) if "end" in script[j] and script[j]["line"] == x["line"]), t["start"])
            nxt = next((script[j]["start"] for j in range(i + 1, len(script)) if "start" in script[j] and script[j]["line"] == x["line"]), t["end"])
            x.update(start=prev, end=max(prev + 0.05, nxt), matched=False)
        x["start"] = min(max(x["start"], t["start"]), t["end"])   # keep inside the sentence's known span
        x["end"] = min(max(x["end"], x["start"] + 0.04), t["end"] + 0.05)
    return script, matched


def chunk_cues(words):
    cues = []
    for key in dict.fromkeys(w["chunk"] for w in words):
        ws = [w for w in words if w["chunk"] == key]
        cues.append({"text": " ".join(w["w"] for w in ws), "words": len(ws), "speech_start": ws[0]["start"], "speech_end": ws[-1]["end"]})
    for i, c in enumerate(cues):
        c["start"] = max(0.0, c["speech_start"] - 0.08)
    for i, c in enumerate(cues):
        nxt = cues[i + 1]["start"] if i + 1 < len(cues) else DURATION - 0.6
        c["end"] = nxt if nxt - c["speech_end"] < 0.75 else c["speech_end"] + 0.45
        if i + 1 == len(cues):
            c["end"] = min(DURATION - 0.6, c["speech_end"] + 1.0)
    return cues


def wrap(text, font):
    if font.getlength(text) <= MAX_LINE_PX:
        return [text]
    w = text.split()
    options = [(" ".join(w[:i]), " ".join(w[i:])) for i in range(1, len(w))]
    fits = [o for o in options if max(font.getlength(x) for x in o) <= MAX_LINE_PX]
    at_comma = [o for o in fits if o[0].endswith(",")]            # break where the voice breathes
    lines = list(min(at_comma or options, key=lambda o: max(font.getlength(o[0]), font.getlength(o[1]))))
    if max(font.getlength(x) for x in lines) > MAX_LINE_PX:
        raise ValueError(f"caption does not fit two lines: {text}")
    return lines


def stamp(t, ass=False):
    cs = int(round(t * (100 if ass else 1000)))
    unit = 100 if ass else 1000
    h, rem = divmod(cs, 3600 * unit)
    m, rem = divmod(rem, 60 * unit)
    s, f = divmod(rem, unit)
    return f"{h}:{m:02d}:{s:02d}.{f:02d}" if ass else f"{h:02d}:{m:02d}:{s:02d},{f:03d}"


def main():
    CAPS.mkdir(exist_ok=True)
    timing = json.load(open(AUDIO / "timing.json", encoding="utf-8"))
    heard = recognise(timing)
    words, matched = align(heard, timing)
    cues = chunk_cues(words)

    joined = " ".join(c["text"] for c in cues)
    clean = (SCRIPT / "narration_clean.txt").read_text(encoding="utf-8")
    assert joined.split() == clean.split() == " ".join(TEXT).split(), "caption words differ from narration_clean.txt"
    assert all(3 <= c["words"] <= 5 for c in cues), [c for c in cues if not 3 <= c["words"] <= 5]

    font = ImageFont.truetype(str(FONT_DIR / "Montserrat-Bold.ttf"), EM_PX)
    srt, events = [], []
    for i, c in enumerate(cues, 1):
        c["lines"] = wrap(c["text"], font)
        srt.append(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n" + "\n".join(c["lines"]) + "\n")
        body = r"\N".join(c["lines"])
        events.append(f"Dialogue: 0,{stamp(c['start'], True)},{stamp(c['end'], True)},Short,,0,0,0,,{{\\an5\\pos({W // 2},{CENTRE_Y})\\fad(110,90)\\blur0.6}}{body}")
    (CAPS / "subtitles.srt").write_text("\n".join(srt), encoding="utf-8")
    # colours are &HAABBGGRR: text #F4F6FA, outline near-black navy, soft translucent shadow
    (CAPS / "subtitles.ass").write_text(f"""[Script Info]
Title: What is dark energy? - Restora Science
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Short,Montserrat,{FONT_SIZE},&H00FAF6F4,&H00FAF6F4,&H00140C08,&H64000000,-1,0,0,0,100,100,0,0,1,4.2,5,5,120,120,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n", encoding="utf-8-sig")
    off = [abs(c["speech_start"] - timing[li]["start"]) for li in range(len(LINES))
           for c in [next(c for c in cues if TEXT[li].startswith(c["text"]))]]
    report = {"recogniser": "faster-whisper small.en (timing only)", "script_words": len(words), "words_matched_by_recogniser": matched,
              "unmatched_words": [w["w"] for w in words if not w["matched"]], "recognised_text": " ".join(h["w"] for h in heard),
              "cues": len(cues), "words_per_cue": [c["words"] for c in cues], "max_sentence_start_offset_s": round(max(off), 3),
              "median_sentence_start_offset_s": round(sorted(off)[len(off) // 2], 3)}
    json.dump({"report": report, "cues": cues, "words": words}, open(CAPS / "alignment.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps(report, indent=1))
    for c in cues:
        print(f"{c['start']:6.2f}-{c['end']:6.2f}  {' / '.join(c['lines'])}")


if __name__ == "__main__":
    main()
