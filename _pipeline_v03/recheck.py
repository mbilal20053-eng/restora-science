"""Re-transcribe every flagged sentence in isolation (cut from the assembled narration).

A sentence passes if its own audio transcribes to the script.  Results are written back into
Editing/audio/narration_check.json under "isolated_recheck".
"""
import difflib
import json

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

from common import EDIT, VOICE
from subs import norm_words

path = EDIT / "audio" / "narration_check.json"
report = json.load(open(path, encoding="utf-8"))
model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=3)
for c in report:
    if not c["sentences_below_80pct"]:
        continue
    n = c["chapter"]
    tm = json.load(open(VOICE / f"chapter_{n:02d}/timing.json", encoding="utf-8"))
    audio, sr = sf.read(VOICE / f"chapter_{n:02d}/chapter_{n:02d}_narration.wav", dtype="float32")
    for item in c["sentences_below_80pct"]:
        s = next(x for x in tm["sentences"] if x["text"] == item["script"])
        clip = audio[int(max(0, s["start"] - 0.25) * sr):int((s["end"] + 0.25) * sr)]
        clip16 = resample_poly(np.concatenate([np.zeros(sr // 2, np.float32), clip, np.zeros(sr // 2, np.float32)]), 1, sr // 16000).astype(np.float32)
        segs, _ = model.transcribe(clip16, language="en", beam_size=5, condition_on_previous_text=False)
        heard = " ".join(x.text.strip() for x in segs)
        ratio = difflib.SequenceMatcher(None, norm_words(s["text"]), norm_words(heard), autojunk=False).ratio()
        words = len(s["text"].split())
        item["isolated_recheck"] = {"heard": heard, "match": round(ratio, 2), "seconds": round(s["end"] - s["start"], 2), "words": words,
                                    "seconds_per_word": round((s["end"] - s["start"]) / words, 2), "rms": round(float(np.sqrt(np.mean(clip ** 2))), 4)}
        print(f"ch{n} @{item['at']} match={ratio:.2f} dur={s['end'] - s['start']:.1f}s words={words}\n  S: {s['text']}\n  H: {heard}", flush=True)
json.dump(report, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
