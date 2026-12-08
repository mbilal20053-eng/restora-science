"""Replace individual narration sentences in place after a pronunciation fix.

Each corrected sentence starts at its original time and must fit before the next one, so the
chapter length and the picture timeline do not change.  Superseded takes are kept on disk.
Usage: python patch_narration.py
"""
import json

import numpy as np
import soundfile as sf

from common import SCRIPT, SR, VOICE, N
from pronunciation import write_guide
from tts import synth

MIN_GAP = 0.12


def main():
    write_guide(SCRIPT / "pronunciation_guide.md")
    changed = {}
    for n in range(1, N + 1):
        folder = VOICE / f"chapter_{n:02d}"
        tm = json.load(open(folder / "timing.json", encoding="utf-8"))
        wav = folder / f"chapter_{n:02d}_narration.wav"
        audio, sr = sf.read(wav, dtype="float32")
        assert sr == SR
        sents = tm["sentences"]
        takes, gains = [], []
        for s in sents:
            f = s["file"]
            name = f if f == "title" or f.startswith("intro") else f.rsplit("_", 1)[0]
            a, fname = synth(folder, name, s["text"])
            i0 = int(round(s["start"] * SR))
            old = audio[i0:int(round(s["end"] * SR))]
            same = len(old) == len(a) and float(np.corrcoef(old, a)[0, 1]) > 0.999
            if same:
                gains.append(float(np.dot(old, a) / np.dot(a, a)))
            takes.append((same, a, fname, name))
        gain = float(np.median(gains))
        count = 0
        for k, (s, (same, a, fname, name)) in enumerate(zip(sents, takes)):
            if same:
                continue
            i0 = int(round(s["start"] * SR))
            limit = int(round((sents[k + 1]["start"] - MIN_GAP) * SR)) if k + 1 < len(sents) else len(audio)
            new = a * gain
            assert i0 + len(new) <= limit, f"ch{n} sentence {k} does not fit: {len(new) / SR:.2f}s in {(limit - i0) / SR:.2f}s: {s['text']}"
            old_end = int(round(s["end"] * SR))
            audio[i0:max(old_end, i0 + len(new))] = 0
            audio[i0:i0 + len(new)] = new
            s["end"] = (i0 + len(new)) / SR
            if not (name == "title" or name.startswith("intro")):
                s["file"] = fname
            count += 1
            print(f"ch{n:02d} replaced: {s['text'][:90]}", flush=True)
        if count:
            audio *= min(1.0, 0.89 / float(np.abs(audio).max()))
            sf.write(wav, audio, SR, subtype="PCM_24")
            json.dump(tm, open(folder / "timing.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            changed[n] = count
    print("changed sentences per chapter:", changed)
    print("CHAPTERS", " ".join(str(n) for n in changed))


if __name__ == "__main__":
    main()
