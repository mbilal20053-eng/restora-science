"""Build one editable "chapter project" (edit decision list) per chapter.

Usage: python edl.py            -> Editing/chapter_projects/chapter_NN.json + Editing/transitions/transitions.json
"""
import json
import re

from common import ASSETS, EDIT, FPS, PIPE, VOICE, parse_chapter, N

XFADE = 36          # frames of cross-dissolve between visuals (1.2 s)
FADE = 36           # fade from / to black at chapter edges
WEIGHT = {"diagram": 1.45, "video": 1.2, "image": 1.0}
CREDIT_MAX = 92


def tidy_title(s):
    s = re.sub(r"\s*\((?:NIRCam|MIRI|annotated|wide-field view|ground-based image)[^)]*\)", "", s, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip(" .")
    if len(s) > 74:
        s = s[:74].rsplit(" ", 1)[0] + "…"
    return s


def label_kind(rec, override):
    if "type" in override:
        return override["type"]
    title = rec["title"].lower()
    desc = rec.get("description", "").lower()
    both = title + " " + desc[:500]
    if re.search(r"simulat", title) or re.search(r"(this|computer|supercomputer|numerical) simulation|simulated image", desc[:500]):
        return "Computer simulation"
    if re.search(r"artist.{0,3}s? (impression|concept|rendering|animation|illustration|view)|illustration|artist concept", both):
        return "Artist’s impression"
    if re.search(r"animation|animated", title) or (rec["kind"] == "video" and re.search(r"this animation", desc[:500])):
        return "Animation"
    if re.search(r"diagram|infographic|schematic", title):
        return "Diagram"
    return ""


def credit_line(rec, override):
    c = override.get("credit") or rec.get("credit") or rec["source"]
    c = re.sub(r"\s+", " ", c).strip(" .")
    c = re.sub(r"^(Image )?Credits?:\s*", "", c, flags=re.I)
    c = re.split(r"\s*(?:Music|Soundtrack)\b", c)[0].strip(" .;,")
    if len(c) > CREDIT_MAX:
        c = c[:CREDIT_MAX].rsplit(" ", 1)[0].rstrip(",;/") + " et al."
    if rec["source"] != "NASA Image and Video Library" and rec["source"].split("/")[0] not in c:
        c = f"{c} · {rec['source']}"
    if rec["source"] != "NASA Image and Video Library":
        c += " · CC BY 4.0"
    return c


def allocate(items, frames):
    """Split `frames` between items by weight, respecting maximum lengths of video clips."""
    lens = [0] * len(items)
    free, left = list(range(len(items))), frames
    while free:
        tw = sum(WEIGHT[items[i]["kind"]] for i in free)
        capped = [i for i in free if items[i].get("max") and left * WEIGHT[items[i]["kind"]] / tw > items[i]["max"]]
        if not capped:
            acc = 0.0
            used = 0
            for i in free:
                acc += left * WEIGHT[items[i]["kind"]] / tw
                lens[i] = int(round(acc)) - used
                used += lens[i]
            return lens
        for i in capped:
            lens[i] = items[i]["max"]
            left -= lens[i]
            free.remove(i)
    lens[-1] += left     # every item is a short clip: the last one holds its final frame
    return lens


def build():
    picks = json.load(open(PIPE / "picks.json", encoding="utf-8"))
    assets = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
    ov = json.load(open(PIPE / "overrides.json", encoding="utf-8")) if (PIPE / "overrides.json").exists() else {}
    (EDIT / "chapter_projects").mkdir(exist_ok=True)
    problems, offset = [], 0.0
    for ch in range(1, N + 1):
        if not (VOICE / f"chapter_{ch:02d}/timing.json").exists():     # narration not ready yet: plan it later
            continue
        tm = json.load(open(VOICE / f"chapter_{ch:02d}/timing.json", encoding="utf-8"))
        title, scenes = parse_chapter(ch)
        rows = picks[str(ch)]
        assert len(rows) == len(scenes) == len(tm["scenes"]), (ch, len(rows), len(scenes))
        total = tm["frames"]
        card_a, card_b = (int(round(x * FPS)) for x in tm["card"])
        bounds = [card_b]
        for a, b in zip(tm["scenes"][:-1], tm["scenes"][1:]):
            bounds.append(int(round((a["end"] + b["start"]) / 2 * FPS)))
        bounds.append(total)
        tail_frames = 0
        if ch == N:        # closing card over the final fade
            tail_frames = int(11.0 * FPS)
            bounds[-1] = total - tail_frames
        shots = []
        for si, row in enumerate(rows):
            items = []
            for p in row:
                if isinstance(p, str) and p.startswith("G:"):          # 3D render registered by globes.py
                    p = next((int(k) for k, r in assets.items() if r.get("render") == p[2:]), None)
                    if p is None:
                        problems.append(f"ch{ch} scene {si + 1}: render missing")
                        continue
                if isinstance(p, str):
                    items.append({"kind": "diagram", "name": p[2:]})
                    continue
                rec = assets.get(str(p))
                o = ov.get(str(p), {})
                if not rec or o.get("drop"):
                    continue
                it = {"kind": rec["kind"], "asset": p, "file": rec["file"], "caption": o.get("caption") or tidy_title(rec["title"]),
                      "label": label_kind(rec, o), "credit": credit_line(rec, o), "fit": o.get("fit"), "focus": o.get("focus"), "ss": o.get("ss", 0.0)}
                if it["label"] and "caption" not in o:     # do not repeat the label inside the caption
                    short = re.sub(r"^(?:artist.?s?\s+(?:impression|concept|rendering|animation|view)(?:\s+of)?|illustration(?:\s+of)?|simulation(?:\s+of)?|animation of)\s*[:\-–]?\s*",
                                   "", it["caption"], flags=re.I)
                    short = re.sub(r"\s*(?:\((?:artist.?s?\s+(?:impression|concept)|illustration|simulation)\)|\bartist.?s?\s+(?:impression|concept)$)\s*", "", short, flags=re.I).strip(" :-–")
                    if len(short) > 3:
                        it["caption"] = short[0].upper() + short[1:]
                if rec["kind"] == "video":
                    it["max"] = max(90, int((min(o.get("se", rec["duration"]), rec["duration"]) - it["ss"]) * FPS) - 3)
                items.append(it)
            if not items:
                problems.append(f"ch{ch} scene {si + 1}: no usable visual")
                continue
            lens = allocate(items, bounds[si + 1] - bounds[si])
            pos = bounds[si]
            for it, ln in zip(items, lens):
                it.update(start=pos, end=pos + ln, scene=si)
                it.pop("max", None)
                pos += ln
                shots.append(it)
                if ln > 32 * FPS:
                    problems.append(f"ch{ch} scene {si + 1}: {it.get('asset', it.get('name'))} held {ln / FPS:.0f}s")
        first_img = next(s for s in shots if s["kind"] == "image")
        head = []
        if ch == 1:
            ie = int(round(tm["intro_end"] * FPS))
            intro = json.load(open(ASSETS / "intro.json", encoding="utf-8"))
            rec = assets[str(intro["asset"])]
            head.append({"kind": "intro", "start": 0, "end": card_a, "intro_end": ie, "asset": intro["asset"], "file": rec["file"], "ss": intro.get("ss", 0),
                         "caption": tidy_title(rec["title"]), "label": "", "credit": credit_line(rec, ov.get(str(intro["asset"]), {}))})
        head.append({"kind": "card", "start": card_a, "end": card_b, "chapter": ch, "title": title, "background": first_img["file"]})
        if tail_frames:
            shots.append({"kind": "outro", "start": total - tail_frames, "end": total})
        edl = {"chapter": ch, "title": title, "fps": FPS, "frames": total, "offset_seconds": offset, "crossfade_frames": XFADE,
               "fade_frames": FADE, "audio": f"Editing/audio/chapter_{ch:02d}_mix.wav", "shots": head + shots}
        for a, b in zip(edl["shots"][:-1], edl["shots"][1:]):
            assert a["end"] == b["start"], (ch, a, b)
        assert edl["shots"][0]["start"] == 0 and edl["shots"][-1]["end"] == total, ch
        json.dump(edl, open(EDIT / "chapter_projects" / f"chapter_{ch:02d}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        n_vis = sum(s["kind"] in ("image", "video", "diagram") for s in edl["shots"])
        print(f"ch{ch:02d} frames={total} visuals={n_vis} mean={(total - card_b) / n_vis / FPS:.1f}s")
        offset += total / FPS
    json.dump({"dissolve_frames": XFADE, "chapter_fade_frames": FADE, "type": "linear-light cross-dissolve with smoothstep easing",
               "chapter_join": "fade to black, then fade from black into the next title card, over continuous music"},
              open(EDIT / "transitions" / "transitions.json", "w"), indent=1)
    used = [s["asset"] for ch in range(1, N + 1) if (EDIT / "chapter_projects" / f"chapter_{ch:02d}.json").exists() for s in json.load(open(EDIT / "chapter_projects" / f"chapter_{ch:02d}.json", encoding="utf-8"))["shots"] if "asset" in s]
    names = [s["name"] for ch in range(1, N + 1) if (EDIT / "chapter_projects" / f"chapter_{ch:02d}.json").exists() for s in json.load(open(EDIT / "chapter_projects" / f"chapter_{ch:02d}.json", encoding="utf-8"))["shots"] if s["kind"] == "diagram"]
    print(f"total {offset:.1f}s ({offset / 60:.2f} min); archive assets used {len(used)} unique {len(set(used))}; diagrams {len(names)} unique {len(set(names))}")
    print("\n".join(problems) if problems else "no timeline problems")


if __name__ == "__main__":
    build()
