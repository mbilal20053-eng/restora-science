"""Generate narration chapter by chapter with Kokoro, sentence by sentence (resumable).

Usage: python tts.py [chapter numbers...]   (default: all 12)
Outputs per chapter:
  Voiceover/chapter_NN/seg_*.wav           one file per sentence (24 kHz source)
  Voiceover/chapter_NN/chapter_NN_narration.wav   assembled, 48 kHz 24-bit mono
  Voiceover/chapter_NN/timing.json         exact sentence and scene timing
"""
import hashlib
import json
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from common import MODELS, N, PIPE, SR, VOICE, parse_chapter
from pronunciation import spoken, write_guide

VOICE_MIX = (("am_michael", 0.65), ("am_onyx", 0.35))
SPEED = 0.80
SENT_PAUSE = 1.00
PARA_PAUSE = 2.60
TARGET = 500.0  # seconds per chapter; longer chapters simply run longer
INTRO_TEXT = [
    "This is RestoraScience.",
    "Tonight, we travel through the entire history of the universe, from its first moments to its distant future.",
    "Settle in, and let the stars come slowly into view.",
]
NUMBER = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty", "Twenty-one", "Twenty-two", "Twenty-three", "Twenty-four"]

_engine = None


def engine():
    global _engine
    if _engine is None:
        from kokoro_onnx import Kokoro
        k = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
        style = sum(k.get_voice_style(n) * w for n, w in VOICE_MIX)
        _engine = (k, style)
    return _engine


def trim(a, sr, thresh=0.004, pad=0.06):
    idx = np.where(np.abs(a) > thresh)[0]
    if len(idx) == 0:
        raise ValueError("silent segment")
    lo = max(0, idx[0] - int(pad * sr))
    hi = min(len(a), idx[-1] + int(pad * sr * 2))
    a = a[lo:hi].copy()
    n = int(0.012 * sr)
    a[:n] *= np.linspace(0, 1, n)
    a[-n:] *= np.linspace(1, 0, n)
    return a


def synth(outdir, name, text):
    say = spoken(text)
    key = hashlib.sha1(f"{say}|{SPEED}|{VOICE_MIX}".encode()).hexdigest()[:10]
    path = outdir / f"{name}_{key}.wav"
    if not path.exists():
        for old in outdir.glob(f"{name}_*.wav"):
            old.rename(old.with_suffix(".superseded"))
        k, style = engine()
        a, sr = k.create(say, voice=style, speed=SPEED, lang="en-us")
        a = trim(np.asarray(a, dtype=np.float32), sr)
        words = len(say.split())
        if not (words / 6.0 <= len(a) / sr <= words / 1.0 + 3):
            raise ValueError(f"suspicious duration {len(a)/sr:.1f}s for {words} words: {text}")
        sf.write(path, a, sr, subtype="PCM_24")
    a, sr = sf.read(path, dtype="float32")
    return resample_poly(a, SR // sr, 1).astype(np.float32), path.name


def build(n):
    title, scenes = parse_chapter(n)
    outdir = VOICE / f"chapter_{n:02d}"
    outdir.mkdir(parents=True, exist_ok=True)

    title_audio, _ = synth(outdir, "title", f"Chapter {NUMBER[n]}. {title}.")
    intro = [synth(outdir, f"intro_{i}", t)[0] for i, t in enumerate(INTRO_TEXT)] if n == 1 else []
    segs = []
    for i, sc in enumerate(scenes):
        row = []
        for j, s in enumerate(sc["sentences"]):
            a, fname = synth(outdir, f"seg_{i:02d}_{j:02d}", s)
            row.append((s, a, fname))
        segs.append(row)
        print(f"ch{n:02d} scene {i + 1}/{len(scenes)}", flush=True)

    speech = sum(len(a) for r in segs for _, a, _ in r) / SR
    n_sent_gaps = sum(len(r) - 1 for r in segs)
    n_para_gaps = len(segs) - 1

    chunks, timing = [], {"chapter": n, "title": title, "sentences": [], "scenes": []}
    pos = 0

    def add(a):
        nonlocal pos
        chunks.append(a)
        pos += len(a)

    def silence(sec):
        add(np.zeros(int(round(sec * SR)), dtype=np.float32))

    def say_line(text, a, fname):
        start = pos / SR
        add(a)
        timing["sentences"].append({"start": start, "end": pos / SR, "text": text, "file": fname})

    if n == 1:
        silence(4.0)
        for i, (t, a) in enumerate(zip(INTRO_TEXT, intro)):
            say_line(t, a, f"intro_{i}")
            silence(1.0)
        silence(2.5)
        timing["intro_end"] = pos / SR
    card_start = pos / SR
    silence(2.2)
    say_line(f"Chapter {NUMBER[n]}. {title}.", title_audio, "title")
    silence(2.8)
    timing["card"] = [card_start, pos / SR]

    tail = 26.0 if n == N else 2.6
    fixed = pos / SR + speech + tail
    nominal = n_sent_gaps * SENT_PAUSE + n_para_gaps * PARA_PAUSE
    scale = float(np.clip((TARGET - fixed) / nominal, 0.85, 1.6))
    sp, pp = SENT_PAUSE * scale, PARA_PAUSE * scale

    for i, row in enumerate(segs):
        sstart = pos / SR
        for j, (text, a, fname) in enumerate(row):
            say_line(text, a, fname)
            if j < len(row) - 1:
                silence(sp)
        if i < len(segs) - 1:
            silence(pp)
        timing["scenes"].append({"index": i, "start": sstart, "end": pos / SR, "vis": scenes[i]["vis"]})
    silence(tail)
    # pad to a whole number of video frames
    frames = int(np.ceil(pos / SR * 30))
    silence(frames / 30 - pos / SR)

    audio = np.concatenate(chunks)
    audio *= min(1.0, 0.89 / float(np.abs(audio).max()))  # headroom: no clipped samples
    dur = len(audio) / SR
    timing.update(duration=dur, frames=frames, pause_scale=scale, speech_seconds=speech)
    words = sum(len(s["text"].split()) for s in scenes)
    timing["words"] = words
    timing["wpm_effective"] = words / ((dur - fixed + speech + tail - tail) / 60)
    sf.write(outdir / f"chapter_{n:02d}_narration.wav", audio, SR, subtype="PCM_24")
    json.dump(timing, open(outdir / "timing.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    narr = timing["scenes"][-1]["end"] - timing["scenes"][0]["start"]
    timing["wpm_effective"] = words / (narr / 60)
    json.dump(timing, open(outdir / "timing.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"DONE ch{n:02d} duration={dur:.1f}s words={words} wpm={timing['wpm_effective']:.0f} pause_scale={scale:.2f} peak={np.abs(audio).max():.2f}", flush=True)


if __name__ == "__main__":
    from common import SCRIPT
    write_guide(SCRIPT / "pronunciation_guide.md")
    for n in [int(x) for x in sys.argv[1:]] or range(1, N + 1):
        build(n)
