"""Benchmark candidate Kokoro narrator voices: pace, pitch, transcription accuracy, CPU speed."""
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly

HERE = Path(__file__).parent
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
k = Kokoro(str(HERE / "models/kokoro-v1.0.onnx"), str(HERE / "models/voices-v1.0.bin"))

TEXT = [
    "Find a dark place on a clear night, far from streetlamps, and give your eyes some time.",
    "That soft band is the Milky Way, our own galaxy, seen from the inside.",
    "In nineteen twenty-seven, the Belgian priest and physicist Georges Lemaître independently reached an expanding solution.",
    "When we measure how things move under gravity, we repeatedly find signs of far more mass than we can see.",
]


def blend(a, b, w):
    return k.get_voice_style(a) * w + k.get_voice_style(b) * (1 - w)


def f0(x, sr):
    vals = []
    n = int(sr * 0.04)
    for i in range(0, len(x) - n, n):
        fr = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt(np.mean(fr ** 2)) < 0.03:
            continue
        ac = np.fft.irfft(np.abs(np.fft.rfft(fr, 4096)) ** 2)
        lo, hi = int(sr / 300), int(sr / 60)
        j = lo + int(np.argmax(ac[lo:hi]))
        if ac[j] > 0.4 * ac[0]:
            vals.append(sr / j)
    return float(np.median(vals)) if vals else 0.0


cands = {
    "mix_michael65_onyx35": blend("am_michael", "am_onyx", 0.65),
    "mix_michael80_onyx20": blend("am_michael", "am_onyx", 0.80),
    "mix_george50_onyx50": blend("bm_george", "am_onyx", 0.5),
}
asr = WhisperModel("base.en", device="cpu", compute_type="int8")
ref = re.sub(r"[^a-z ]", "", " ".join(TEXT).lower().replace("-", " ").replace("î", "i")).split()
for name, v in cands.items():
    t = time.time()
    parts = []
    lang = "en-gb" if name.startswith("bm") else "en-us"
    for s in TEXT:
        a, sr = k.create(s, voice=v, speed=0.83, lang=lang)
        parts.append(a)
    gen = time.time() - t
    x = np.concatenate(parts)
    sf.write(OUT / f"{name}.wav", x, sr)
    dur = len(x) / sr
    segs, _ = asr.transcribe(resample_poly(x, 2, 3).astype(np.float32), beam_size=1)
    hyp = re.sub(r"[^a-z ]", "", " ".join(s.text for s in segs).lower().replace("-", " ")).split()
    import difflib
    acc = difflib.SequenceMatcher(None, ref, hyp, autojunk=False).ratio()
    words = len(" ".join(TEXT).split())
    print(f"{name:22s} dur={dur:5.1f}s wpm_no_pauses={words / dur * 60:5.1f} f0={f0(x, sr):5.1f}Hz asr_match={acc:.3f} rtf={gen / dur:.2f} peak={np.abs(x).max():.2f}")
