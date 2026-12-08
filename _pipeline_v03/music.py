"""Original ambient score and per-chapter audio mix.

The music is synthesised here from sine partials and filtered noise (no samples, loops or
third-party material), as one continuous piece so chapter joins are seamless.

Usage: python music.py            (needs every Voiceover/chapter_NN/timing.json)
       python music.py 7 8        re-mix only these chapters, reusing the saved score
Writes Assets/Music/ambient_score_chNN.wav, Editing/audio/chapter_NN_mix.wav, mix_report.json
"""
import json
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import butter, sosfilt

from common import ASSETS, EDIT, SR, VOICE, N as NCH

NARR_LUFS = -17.5      # narration loudness before mixing
MUSIC_LUFS = -37.0     # music under narration (about 20 LU below the voice)
LIFT_DB = 7.0          # gentle rise on title cards, intro and ending
CHORD = 38.0           # seconds between chord changes
XF = 16.0              # chord cross-fade

# soft, consonant voicings as MIDI notes; one family per chapter keeps colour changing slowly
FAMILIES = [
    [[38, 45, 54, 61, 64], [35, 42, 54, 57, 64], [31, 43, 54, 59, 62], [33, 45, 52, 59, 64]],   # D
    [[36, 43, 52, 59, 62], [33, 45, 52, 55, 62], [29, 41, 52, 57, 60], [31, 43, 50, 57, 60]],   # C
    [[33, 40, 52, 59, 60], [29, 41, 48, 57, 64], [36, 43, 52, 55, 62], [31, 43, 50, 55, 62]],   # A minor
    [[41, 48, 57, 64, 67], [38, 45, 53, 60, 64], [34, 46, 53, 57, 62], [36, 43, 53, 58, 62]],   # F
    [[40, 47, 55, 62, 66], [36, 43, 52, 59, 66], [33, 45, 52, 55, 59], [35, 42, 50, 57, 64]],   # E minor
    [[34, 41, 50, 57, 60], [31, 43, 50, 53, 62], [39, 46, 55, 58, 62], [41, 48, 53, 58, 63]],   # B flat
]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


class Score:
    def __init__(self, total):
        rng = np.random.default_rng(2027)
        n = int(total / CHORD) + 2
        self.chords = []
        order = [0, 1, 2, 3]
        for i in range(n):
            fam = FAMILIES[(int(i * CHORD // 610) + 2) % len(FAMILIES)]     # Video 02 starts in A minor
            if i % 4 == 0:
                order = [0] + list(rng.permutation([1, 2, 3]))
            notes = fam[order[i % 4]]
            voices = []
            for k, m in enumerate(notes):
                voices.append({"f": hz(m), "amp": (0.9 if k == 0 else 0.62 if k == 1 else 0.40) * rng.uniform(0.8, 1.1),
                               "pan": 0.5 if k == 0 else rng.uniform(0.18, 0.82), "det": rng.uniform(0.07, 0.22),
                               "lfo": rng.uniform(1 / 47, 1 / 17), "ph": rng.uniform(0, 2 * np.pi, 6)})
            self.chords.append(voices)
        self.noise_rng = np.random.default_rng(99)
        self.sos = butter(2, [90, 520], "bandpass", fs=SR, output="sos")
        self.zi = np.zeros((2, self.sos.shape[0], 2))

    def block(self, t0, n):
        t = t0 + np.arange(n) / SR
        out = np.zeros((n, 2), np.float64)
        first = max(0, int((t0 - XF) // CHORD))
        last = int(t[-1] // CHORD) + 1
        for i in range(first, min(last + 1, len(self.chords))):
            start, end = i * CHORD - XF / 2, (i + 1) * CHORD + XF / 2
            if end <= t[0] or start >= t[-1]:
                continue
            up = np.clip((t - start) / XF, 0, 1) if i else np.ones(n)
            down = np.clip((end - t) / XF, 0, 1)
            env = np.sin(np.minimum(up, down) * np.pi / 2) ** 2
            sel = env > 0
            if not sel.any():
                continue
            ts, es = t[sel], env[sel]
            for v in self.chords[i]:
                breathe = 0.72 + 0.28 * np.sin(2 * np.pi * v["lfo"] * ts + v["ph"][0])
                tone = np.zeros((len(ts), 2))
                for ch, det in ((0, -v["det"]), (1, v["det"])):
                    f = v["f"] + det
                    sig = np.sin(2 * np.pi * f * ts + v["ph"][1 + ch])
                    sig += 0.5 * np.sin(2 * np.pi * (v["f"] - det * 0.6) * ts + v["ph"][3 + ch])
                    sig += 0.13 * np.sin(2 * np.pi * 2 * f * ts + v["ph"][5]) * (0.6 + 0.4 * np.sin(2 * np.pi * v["lfo"] * 0.63 * ts + ch))
                    if v["f"] < 350:
                        sig += 0.05 * np.sin(2 * np.pi * 3 * f * ts)
                    tone[:, ch] = sig
                pan = np.array([np.cos(v["pan"] * np.pi / 2), np.sin(v["pan"] * np.pi / 2)])
                out[sel] += tone * pan * (v["amp"] * es * breathe)[:, None]
        # distant "space air": band-limited noise with very slow swells
        noise = self.noise_rng.standard_normal((n, 2))
        for ch in range(2):
            y, self.zi[ch] = sosfilt(self.sos, noise[:, ch], zi=self.zi[ch])
            swell = 0.55 + 0.45 * np.sin(2 * np.pi * t / (71 + 9 * ch) + ch * 1.7)
            out[:, ch] += y * swell * 0.55
        return (out * 0.05).astype(np.float32)


def limiter(x, ceiling=0.84):
    """Smooth look-ahead peak limiter."""
    peak = np.abs(x).max(axis=1) if x.ndim == 2 else np.abs(x)
    win = int(0.004 * SR)
    pk = np.maximum.reduceat(peak, np.arange(0, len(peak), win))
    blocks = len(pk)
    g = np.minimum(1.0, ceiling / np.maximum(pk, 1e-9))
    g = np.minimum.reduce([g, np.roll(g, 1), np.roll(g, -1)])
    for i in range(1, blocks):                      # gentle release
        g[i] = min(g[i], g[i - 1] + 0.04)
    for i in range(blocks - 2, -1, -1):             # gentle attack
        g[i] = min(g[i], g[i + 1] + 0.12)
    if g.min() >= 1.0:
        return x
    gain = np.empty(len(peak), np.float32)
    centres = (np.arange(blocks) + 0.5) * win
    for a in range(0, len(peak), 1 << 21):                      # piecewise to limit memory
        b = min(len(peak), a + (1 << 21))
        gain[a:b] = np.interp(np.arange(a, b), centres, g)
    x *= gain[:, None] if x.ndim == 2 else gain
    return x


def main():
    timings = [json.load(open(VOICE / f"chapter_{n:02d}/timing.json", encoding="utf-8")) for n in range(1, NCH + 1)]
    total = sum(t["duration"] for t in timings)
    score = Score(total)
    meter = pyln.Meter(SR)
    hp = butter(2, 65, "highpass", fs=SR, output="sos")
    (ASSETS / "Music").mkdir(exist_ok=True)
    report, t0, music_gain = [], 0.0, None
    only = {int(a) for a in sys.argv[1:]}
    previous = {r['chapter']: r for r in json.load(open(EDIT / 'audio' / 'mix_report.json'))} if only else {}
    for n, tm in enumerate(timings, 1):
        N = tm["frames"] * SR // 30
        if only and n not in only:
            report.append(previous[n])
            continue
        blocks, pos = [], 0
        while not only and pos < N:
            m = min(SR * 20, N - pos)
            blocks.append(score.block(t0 + pos / SR, m))
            pos += m
        if only:
            mus, _ = sf.read(ASSETS / "Music" / f"ambient_score_ch{n:02d}.wav", dtype="float32")
        else:
            mus = np.concatenate(blocks)
        if music_gain is None and not only:   # one fixed gain for the whole film keeps the score continuous
            music_gain = 10 ** ((MUSIC_LUFS - meter.integrated_loudness(mus)) / 20)
        if not only:
            mus *= music_gain
            sf.write(ASSETS / "Music" / f"ambient_score_ch{n:02d}.wav", mus, SR, subtype="PCM_24")

        voice, sr = sf.read(VOICE / f"chapter_{n:02d}/chapter_{n:02d}_narration.wav", dtype="float32")
        assert sr == SR and len(voice) == N, (n, sr, len(voice), N)
        voice = sosfilt(hp, voice).astype(np.float32)
        v_gain = 10 ** ((NARR_LUFS - meter.integrated_loudness(voice)) / 20)
        voice = limiter(voice * v_gain, 0.80)

        # music envelope: lifted where nobody is speaking for several seconds
        t = np.arange(N, dtype=np.float32) / np.float32(SR)
        lift = np.zeros(N, np.float32)
        spans = [(tm["card"][0], tm["card"][1]), (tm["scenes"][-1]["end"], tm["duration"])]
        if n == 1:
            spans.append((0.0, tm["intro_end"]))
        for a, b in spans:
            lift = np.maximum(lift, np.clip(np.minimum((t - a + 2.0) / 2.5, (b + 0.8 - t) / 2.5), 0, 1))
        if n == 1:
            lift = np.where(t < tm["intro_end"], np.maximum(lift, 0.7), lift)
        for s in tm["sentences"]:            # duck under every spoken line, including title and intro
            a, b = int(max(0, s["start"] - 0.5) * SR), int(min(tm["duration"], s["end"] + 0.6) * SR)
            ramp = np.minimum(1, np.minimum(np.arange(b - a), np.arange(b - a)[::-1]) / (0.5 * SR))
            lift[a:b] *= (1 - 0.65 * ramp).astype(np.float32)
        env = 10 ** (lift * LIFT_DB / 20)
        if n == 1:
            env *= np.clip(t / 5.0, 0, 1)
        if n == NCH:
            env *= np.clip((tm["duration"] - t) / 14.0, 0, 1) ** 1.5
        env = env.astype(np.float32)
        del t, lift
        mix = mus * env[:, None]
        mix += voice[:, None]
        mix = limiter(mix, 0.84)
        sf.write(EDIT / "audio" / f"chapter_{n:02d}_mix.wav", mix, SR, subtype="PCM_24")
        loud = meter.integrated_loudness(mix)
        sp = [s for s in tm["sentences"]]
        v_idx = np.concatenate([np.arange(int(s["start"] * SR), int(s["end"] * SR)) for s in sp])
        v_l = meter.integrated_loudness(voice[v_idx])
        mus *= env[:, None]
        m_l = meter.integrated_loudness(mus[v_idx])
        report.append({"chapter": n, "seconds": N / SR, "mix_lufs": round(float(loud), 2), "voice_lufs_speaking": round(float(v_l), 2),
                       "music_lufs_under_speech": round(float(m_l), 2), "peak_dbfs": round(float(20 * np.log10(np.abs(mix).max())), 2),
                       "clipped_samples": int((np.abs(mix) >= 0.999).sum())})
        print(report[-1], flush=True)
        t0 += N / SR
        del mix, mus, voice, env, v_idx
    json.dump(report, open(EDIT / "audio" / "mix_report.json", "w"), indent=1)


if __name__ == "__main__":
    main()
