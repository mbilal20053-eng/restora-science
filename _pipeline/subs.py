"""Transcribe the finished narration, verify it against the script, and write aligned SRT/VTT.

Usage: python subs.py [--asr]      --asr (re)transcribes; otherwise cached transcripts are used
Outputs: Editing/subtitles/*, Final/*.srt, Final/*.vtt, Editing/audio/narration_check.json
"""
import difflib
import json
import re
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from common import EDIT, FINAL, VOICE

SUB = EDIT / "subtitles"
BASENAME = "RestoraScience_The_Dark_Universe"
UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = {w: (i + 2) * 10 for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
DECADES = {w: (i + 2) * 10 for i, w in enumerate("twenties thirties forties fifties sixties seventies eighties nineties".split())}
CENTURY = {"fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20}


def small(w):
    """Value of a word below 100 ('twenty-nine' included), else None."""
    if w in UNITS:
        return UNITS.index(w)
    if w in TENS:
        return TENS[w]
    if "-" in w:
        a, b = w.split("-", 1)
        if a in TENS and b in UNITS[1:10]:
            return TENS[a] + UNITS.index(b)
    return None


def split_word(tok):
    m = re.match(r"^([^A-Za-z0-9]*)(.*?)([^A-Za-z0-9]*)$", tok)
    return m.group(1), m.group(2), m.group(3)


def numerals(words):
    """Group spoken number words into digits. Returns [(display, n_source_words)]."""
    parts = [split_word(w) for w in words]
    low = [p[1].lower() for p in parts]
    out, i, N = [], 0, len(words)

    def open_(k):                      # may the number continue after word k?
        return k + 1 < N and not parts[k][2] and not parts[k + 1][0]

    def emit(text, j):
        out.append((parts[i][0] + text + parts[j][2], j - i + 1))
        return j + 1

    while i < N:
        w = low[i]
        # years and decades such as "nineteen twenty-nine", "sixteen hundred and four", "twenty thirties"
        if w in CENTURY and open_(i):
            nx = low[i + 1]
            if nx in DECADES:
                i = emit(f"{CENTURY[w]}{DECADES[nx]}s", i + 1)
                continue
            v = small(nx)
            if v is not None and v >= 10 and w != "twenty":
                i = emit(f"{CENTURY[w] * 100 + v}", i + 1)
                continue
            if nx == "hundred":
                j, val = i + 1, CENTURY[w] * 100
                if open_(j) and low[j + 1] == "and" and open_(j + 1) and small(low[j + 2]) is not None:
                    j += 2
                    val += small(low[j])
                i = emit(str(val), j)
                continue
        if small(w) is not None or (w == "one" and i + 1 < N):
            j, total, cur, used_scale = i, 0, small(w), False
            while open_(j):
                nx = low[j + 1]
                if nx == "hundred" and cur < 100:
                    cur, j, used_scale = cur * 100, j + 1, True
                elif nx == "thousand" and total == 0:
                    total, cur, j, used_scale = cur * 1000, 0, j + 1, True
                elif nx == "and" and used_scale and open_(j + 1) and small(low[j + 2]) is not None and (cur % 100 == 0):
                    cur, j = cur + small(low[j + 2]), j + 2
                elif used_scale and small(nx) is not None and cur % 100 == 0:
                    cur, j = cur + small(nx), j + 1
                else:
                    break
            val = total + cur
            if open_(j) and low[j + 1] == "point" and open_(j + 1) and small(low[j + 2]) is not None:
                k, dec = j + 1, ""
                while open_(k) and small(low[k + 1]) is not None and small(low[k + 1]) < 10:
                    k += 1
                    dec += str(small(low[k]))
                if dec:
                    i = emit(f"{val}.{dec}", k)
                    continue
            if val >= 21 or (used_scale and val >= 100):
                text = f"{val:,}" if val >= 5000 else str(val)
                i = emit(text, j)
                continue
        out.append((words[i], 1))
        i += 1
    return out


def norm_words(text):
    toks = [d for d, _ in numerals(text.split())]
    s = " ".join(toks).lower().replace(",", "").replace("—", " ").replace("–", " ").replace("-", " ").replace("%", " percent")
    s = s.replace("î", "i").replace("í", "i").replace("é", "e").replace("ö", "o").replace("ó", "o")
    return re.sub(r"[^a-z0-9. ]", "", s).replace(". ", " ").strip(". ").split()


def transcribe(n, model):
    audio, sr = sf.read(VOICE / f"chapter_{n:02d}/chapter_{n:02d}_narration.wav", dtype="float32")
    audio = resample_poly(audio, 1, sr // 16000).astype(np.float32)
    segs, _ = model.transcribe(audio, language="en", beam_size=2, word_timestamps=True, condition_on_previous_text=False, vad_filter=False)
    words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    json.dump(words, open(SUB / f"asr_chapter_{n:02d}.json", "w", encoding="utf-8"), ensure_ascii=False)
    return words


def align_sentence(sent, asr):
    """Time every script word inside a sentence using the transcript; interpolate unmatched ones."""
    words = sent["text"].split()
    s, e = sent["start"], sent["end"]
    near = [a for a in asr if a["e"] > s - 0.3 and a["s"] < e + 0.3]
    ref, owner = [], []
    for k, (disp, cnt) in enumerate(numerals(words)):
        first = sum(c for _, c in numerals(words)[:k])
        for t in norm_words(disp):
            ref.append(t)
            owner.append((first, cnt))
    hyp, htime = [], []
    for a in near:
        for t in norm_words(a["w"]):
            hyp.append(t)
            htime.append((a["s"], a["e"]))
    start = [None] * len(words)
    sm = difflib.SequenceMatcher(None, ref, hyp, autojunk=False)
    matched = 0
    for blk in sm.get_matching_blocks():
        for d in range(blk.size):
            first, _ = owner[blk.a + d]
            if start[first] is None:
                start[first] = min(max(htime[blk.b + d][0], s), e)
            matched += 1
    weights = np.cumsum([0] + [len(w) + 1 for w in words]).astype(float)
    known = [(0, s)] + [(i, t) for i, t in enumerate(start) if t is not None and i > 0] + [(len(words), e)]
    xs = [weights[i] for i, _ in known]
    ys = np.maximum.accumulate([t for _, t in known])
    times = np.interp(weights[:-1], xs, ys)
    return words, times, matched / max(1, len(ref)), " ".join(hyp)


def chunk(words, limit=80):
    """Split a sentence into cue-sized groups, preferring punctuation."""
    text = " ".join(words)
    if len(text) <= limit:
        return [(0, len(words))]
    parts = int(np.ceil(len(text) / limit))
    target = len(text) / parts
    best, pos = None, 0
    for k in range(1, len(words)):
        left = len(" ".join(words[:k]))
        if left > limit:
            break
        score = abs(left - target) - (22 if words[k - 1][-1] in ",;:" else 0) + (8 if words[k - 1].lower() in ("a", "an", "the", "of", "to", "and", "in") else 0)
        if len(text) - left - 1 > limit * (parts - 1):
            score += 200
        if best is None or score < best:
            best, pos = score, k
    rest = chunk(words[pos:], limit)
    return [(0, pos)] + [(a + pos, b + pos) for a, b in rest]


def two_lines(text, width=44):
    if len(text) <= width:
        return text
    words = text.split()
    best = min(range(1, len(words)), key=lambda k: (max(len(" ".join(words[:k])), len(" ".join(words[k:]))), -(words[k - 1][-1] in ",;:.")))
    return " ".join(words[:best]) + "\n" + " ".join(words[best:])


def stamp(t, sep=","):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def main():
    SUB.mkdir(exist_ok=True)
    model = None
    cues, checks, offset, conversions = [], [], 0.0, []
    conversions_fallback = []
    for n in range(1, 13):
        tm = json.load(open(VOICE / f"chapter_{n:02d}/timing.json", encoding="utf-8"))
        cache = SUB / f"asr_chapter_{n:02d}.json"
        if "--asr" in sys.argv or not cache.exists():
            if model is None:
                from faster_whisper import WhisperModel
                model = WhisperModel("base.en", device="cpu", compute_type="int8")
            asr = transcribe(n, model)
            print(f"transcribed ch{n:02d}: {len(asr)} words", flush=True)
        else:
            asr = json.load(open(cache, encoding="utf-8"))
        full_ref = norm_words(" ".join(s["text"] for s in tm["sentences"]))
        full_hyp = norm_words(" ".join(a["w"] for a in asr))
        sm = difflib.SequenceMatcher(None, full_ref, full_hyp, autojunk=False)
        coverage = sum(b.size for b in sm.get_matching_blocks()) / len(full_ref)
        low = []
        for si, sent in enumerate(tm["sentences"]):
            words, times, ratio, heard = align_sentence(sent, asr)
            if ratio < 0.8:
                low.append({"at": round(sent["start"], 1), "match": round(ratio, 2), "script": sent["text"], "heard": heard})
            nxt = tm["sentences"][si + 1]["start"] if si + 1 < len(tm["sentences"]) else tm["duration"]
            disp = numerals(words)
            conversions += [d for d, c in disp if re.search(r"\d", d)]
            tok_words, tok_times, k = [], [], 0
            for d, c in disp:
                tok_words.append(d)
                tok_times.append(times[k])
                k += c
            groups = chunk(tok_words)
            total_chars = max(1, sum(len(w) + 1 for w in tok_words))
            est = [sent["start"] + (sent["end"] - sent["start"]) * sum(len(w) + 1 for w in tok_words[:i]) / total_chars for i in range(len(tok_words))]
            bounds = [sent["start"]] + [float(tok_times[a]) for a, _ in groups[1:]] + [sent["end"]]
            if any(y - x < max(0.9, len(" ".join(tok_words[a:b])) / 28) for (a, b), x, y in zip(groups, bounds, bounds[1:])):
                tok_times = est          # transcript too patchy here: space cues by text length
                conversions_fallback.append((n, sent["text"]))
            split = []
            for a, b in groups:
                t_a = sent["start"] if a == 0 else float(tok_times[a])
                t_b = sent["end"] if b == len(tok_words) else float(tok_times[b])
                if t_b - t_a > 7.0 and b - a >= 6:
                    mid = min(range(a + 3, b - 2), key=lambda k: abs(float(tok_times[k]) - (t_a + t_b) / 2) - (1.2 if tok_words[k - 1][-1] in ",;:" else 0))
                    split += [(a, mid), (mid, b)]
                else:
                    split.append((a, b))
            groups = split
            for gi, (a, b) in enumerate(groups):
                cs = sent["start"] if gi == 0 else float(tok_times[a])
                ce = float(tok_times[groups[gi + 1][0]]) - 0.04 if gi + 1 < len(groups) else min(sent["end"] + 0.45, nxt - 0.05)
                ce = max(ce, cs + 0.4)
                cues.append([offset + cs, offset + ce, two_lines(" ".join(tok_words[a:b]))])
        checks.append({"chapter": n, "sentences": len(tm["sentences"]), "script_words_normalised": len(full_ref),
                       "transcript_match": round(coverage, 4), "sentences_below_80pct": low})
        print(f"ch{n:02d} transcript match {coverage:.1%}, sentences below 80%: {len(low)}", flush=True)
        offset += tm["duration"]
    for a, b in zip(cues, cues[1:]):
        if a[1] > b[0] - 0.01:
            a[1] = b[0] - 0.01
    srt = "".join(f"{i}\n{stamp(s)} --> {stamp(e)}\n{t}\n\n" for i, (s, e, t) in enumerate(cues, 1))
    vtt = "WEBVTT\n\n" + "".join(f"{stamp(s, '.')} --> {stamp(e, '.')}\n{t}\n\n" for s, e, t in cues)
    for folder in (SUB, FINAL):
        (folder / f"{BASENAME}.srt").write_text(srt, encoding="utf-8")
        (folder / f"{BASENAME}.vtt").write_text(vtt, encoding="utf-8")
    json.dump(checks, open(EDIT / "audio" / "narration_check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    (SUB / "numeral_conversions.txt").write_text("\n".join(sorted(set(conversions))), encoding="utf-8")
    durs = [e - s for s, e, _ in cues]
    print(f"sentences timed by text length: {len(conversions_fallback)}")
    print(f"{len(cues)} cues; duration min {min(durs):.2f}s max {max(durs):.2f}s; longest line {max(len(l) for c in cues for l in c[2].splitlines())} chars")


if __name__ == "__main__":
    main()
