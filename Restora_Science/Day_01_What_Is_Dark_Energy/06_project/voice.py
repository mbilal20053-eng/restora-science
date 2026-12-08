"""Narration, mastering, ambient bed and final mix.

Outputs in 04_audio/: voice_raw.wav, voice_master.wav, ambient_bed.wav, final_mix.wav,
timing.json (sentence times) and audio_report.json (measured levels).
"""
import json
import re
import subprocess

import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

from config import AUDIO, DURATION, LINES, MODELS, SPOKEN, SR, TEXT, ff

VOICE_MIX = (("am_onyx", 0.55), ("am_michael", 0.45))   # stock Kokoro voices; no cloned voice
LEAD = 0.45          # silence before the first word (picture fades in over 0.5 s)
SPEECH_END = 53.35   # last word ends here, leaving the closing fade
SHORT_PAUSE, LINE_PAUSE, BEAT_PAUSE = 0.45, 0.60, 0.80
TARGET_LUFS = -14.0
BED_BELOW_VOICE = 29.0   # dB (spec: 28-32)


def trim(a, sr, thresh=0.004, pad=0.03):
    idx = np.where(np.abs(a) > thresh)[0]
    a = a[max(0, idx[0] - int(pad * sr)):idx[-1] + int(pad * 2 * sr)].copy()
    n = int(0.012 * sr)
    a[:n] *= np.linspace(0, 1, n)
    a[-n:] *= np.linspace(1, 0, n)
    return a


def pauses():
    out = []
    for i in range(len(LINES) - 1):
        if LINES[i][0] != LINES[i + 1][0]:
            out.append(BEAT_PAUSE)
        elif i in (3, 4, 5):          # the short run: fainter / farther / not slowing / speeding up
            out.append(SHORT_PAUSE)
        else:
            out.append(LINE_PAUSE)
    return out


def narrate():
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    style = sum(k.get_voice_style(n) * w for n, w in VOICE_MIX)
    spoken = [re.sub(r"\d+", lambda m: SPOKEN[m.group()], t) for t in TEXT]
    gaps = pauses()
    target = SPEECH_END - LEAD - sum(gaps)
    # Kokoro's duration changes in steps with speed, so try a small grid and let the pauses take up the rest.
    best = None
    for speed in (0.81, 0.82, 0.80, 0.83, 0.84):
        segs = []
        for s in spoken:
            a, sr = k.create(s, voice=style, speed=speed, lang="en-us")
            segs.append(trim(np.asarray(a, np.float32), sr))
        total = sum(len(a) for a in segs) / sr
        print(f"speed {speed:.2f}: speech {total:.2f}s, target {target:.2f}s", flush=True)
        if best is None or abs(total - target) < abs(best[1] - target):
            best = (speed, total, segs)
        if abs(total - target) <= 1.2:
            break
    speed, total, segs = best
    spare = target - total
    gaps = [round(float(np.clip(g + spare / len(gaps), 0.40, 0.80)), 3) for g in gaps]
    out = np.zeros(int(DURATION * SR), np.float32)
    t, timing = LEAD, []
    for i, a in enumerate(segs):
        a = resample_poly(a, SR // sr, 1).astype(np.float32)
        s = int(round(t * SR))
        out[s:s + len(a)] += a
        timing.append({"line": i, "beat": LINES[i][0], "text": TEXT[i], "spoken": spoken[i], "start": round(s / SR, 3), "end": round((s + len(a)) / SR, 3)})
        t = (s + len(a)) / SR + (gaps[i] if i < len(gaps) else 0)
    sf.write(AUDIO / "voice_raw.wav", out, SR, subtype="PCM_24")
    words = sum(len(x.split()) for x in TEXT)
    return timing, {"voice": "Kokoro-82M (Apache 2.0) stock voices " + " + ".join(f"{n} {w:.0%}" for n, w in VOICE_MIX), "speed": round(speed, 3),
                    "words": words, "speech_start_s": timing[0]["start"], "speech_end_s": timing[-1]["end"], "pauses_s": gaps,
                    "wpm_including_pauses": round(words / (timing[-1]["end"] - timing[0]["start"]) * 60, 1),
                    "wpm_while_speaking": round(words / sum(x["end"] - x["start"] for x in timing) * 60, 1)}


def run(args):
    r = subprocess.run([ff(), "-hide_banner", "-y", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return r.stderr


def ebur(path):
    log = run(["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = log[log.rindex("Summary:"):]
    return {"integrated_lufs": float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)),
            "lra_lu": float(re.search(r"LRA:\s+(-?[\d.]+) LU", tail).group(1)),
            "true_peak_dbfs": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))}


def master(src, dst, chain, channels, ceiling_db):
    """Apply the processing chain, then set loudness with a 4x-oversampled limiter and iterate to target."""
    tmp = AUDIO / "_stage.wav"
    run(["-i", str(src), "-af", chain, "-ar", str(SR), "-ac", str(channels), "-c:a", "pcm_f32le", str(tmp)])
    gain = TARGET_LUFS - ebur(tmp)["integrated_lufs"]
    for _ in range(6):
        lim = 10 ** (ceiling_db / 20)
        run(["-i", str(tmp), "-af", f"volume={gain:.3f}dB,aresample=192000,alimiter=limit={lim:.4f}:attack=3:release=80:level=false,aresample={SR}",
             "-ar", str(SR), "-ac", str(channels), "-c:a", "pcm_s24le", str(dst)])
        m = ebur(dst)
        if abs(m["integrated_lufs"] - TARGET_LUFS) <= 0.15:
            break
        gain += TARGET_LUFS - m["integrated_lufs"]
    tmp.unlink()
    return m


def ambient_bed():
    """Original dark space drone synthesised from sine partials and filtered noise (no samples)."""
    rng = np.random.default_rng(7)
    n = int(DURATION * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    # open fifths on D: root, fifth, octave, ninth, each slightly detuned per ear and slowly breathing
    for f, amp in ((73.42, 1.0), (110.0, 0.62), (146.83, 0.42), (220.0, 0.20), (329.63, 0.09)):
        for ch in range(2):
            for det in (-0.13, 0.11):
                lfo = 0.72 + 0.28 * np.sin(2 * np.pi * rng.uniform(0.025, 0.07) * t + rng.uniform(0, 6.28))
                out[:, ch] += amp * lfo * np.sin(2 * np.pi * (f + det + 0.05 * ch) * t + rng.uniform(0, 6.28))
    air = butter(4, [140, 700], "bandpass", fs=SR, output="sos")
    for ch in range(2):
        noise = sosfilt(air, rng.standard_normal(n))
        swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.045 * t + ch * 1.7)
        out[:, ch] += 0.55 * noise / noise.std() * 0.35 * swell
    out = sosfilt(butter(2, 35, "highpass", fs=SR, output="sos"), out, axis=0)
    fi, fo = int(1.5 * SR), int(2.0 * SR)
    env = np.ones(n)
    env[:fi] = np.sin(np.linspace(0, np.pi / 2, fi)) ** 2
    env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
    return out * env[:, None]


def main():
    AUDIO.mkdir(exist_ok=True)
    timing, report = narrate()
    chain = ("highpass=f=70,equalizer=f=150:t=o:w=1.1:g=2.5,deesser=i=0.35:m=0.5:f=0.5,"
             "acompressor=threshold=-22dB:ratio=2.5:attack=12:release=220:knee=4")
    report["voice_master"] = master(AUDIO / "voice_raw.wav", AUDIO / "voice_master.wav", chain, 1, -1.8)
    report["voice_chain"] = chain

    meter = pyloudnorm.Meter(SR)
    voice, _ = sf.read(AUDIO / "voice_master.wav")
    bed = ambient_bed()
    want = meter.integrated_loudness(voice) - BED_BELOW_VOICE
    bed *= 10 ** ((want - meter.integrated_loudness(bed)) / 20)
    sf.write(AUDIO / "ambient_bed.wav", bed, SR, subtype="PCM_24")
    report["bed_lufs"] = round(float(meter.integrated_loudness(bed)), 2)
    report["bed_relative_to_voice_db"] = round(float(meter.integrated_loudness(bed) - meter.integrated_loudness(voice)), 2)

    mix = np.stack([voice, voice], axis=1) * 10 ** (-3.01 / 20) + bed   # dual mono reads 3 dB louder, so pad
    sf.write(AUDIO / "_mix_in.wav", mix, SR, subtype="FLOAT")
    report["final_mix"] = master(AUDIO / "_mix_in.wav", AUDIO / "final_mix.wav", "anull", 2, -1.8)
    (AUDIO / "_mix_in.wav").unlink()
    json.dump(timing, open(AUDIO / "timing.json", "w", encoding="utf-8"), indent=1)
    json.dump(report, open(AUDIO / "audio_report.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps(report, indent=1))
    for x in timing:
        print(f"{x['start']:6.2f}-{x['end']:6.2f} [{x['beat']}] {x['text']}")


if __name__ == "__main__":
    main()
