"""Choose pictures for every scene automatically from the candidate pool, using the scene's search terms.

Score = words of the scene's terms found in the title (x3) and description (x1). Candidates must be images of at least
1400 px on the long side, not obvious people/press/logo photos, and are never reused. Writes picks.json and picks_report.md.
"""
import json
import re
from collections import defaultdict

from common import ASSETS, N, PIPE, SCRIPT

PER_SCENE = 4
BAD = re.compile(r"briefing|conference|signing|ceremony|portrait|award|visits?\b|team\b|press|interview|logo|poster|patch|emblem|crew\b|students?|employees|"
                 r"exhibit|t-shirt|sticker|podium|speaks|speaker|audience|celebrat|anniversary|reception|badge|mascot|training|workshop|panel|lecture|"
                 r"meeting|handshake|unveil|tour\b|laboratory work|clean room|technician|engineers?\b|rollout|launch pad|stack\b|crawler", re.I)
BADID = re.compile(r"^(KSC|ARC|jsc|GRC|MSFC|LRC|HQ|iss0|STS|sts|S\d\d-|AS\d\d|as\d\d|ISS|GSFC_2\d{7}_Archive)", re.I)
STOP = set("the and with from that this over under into near light image images picture nasa space telescope illustration diagram sky night stars star".split())


def words(t):
    return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 3 and w not in STOP]


def main():
    db = json.load(open(ASSETS / "_candidates/candidates.json", encoding="utf-8"))["items"]
    by = defaultdict(list)
    for c in db:
        by[(c["chapter"], c["query"])].append(c)
    used, picks, report = set(), {}, ["# Automatic picture selection", ""]
    titles = set()
    for ch in range(1, N + 1):
        lines = (SCRIPT / f"chapter_{ch:02d}.md").read_text(encoding="utf-8").splitlines()
        scenes = [[x.strip() for x in ln[4:].split("|") if x.strip()][:3] for ln in lines if ln.startswith("@vis")]
        rows = []
        for si, terms in enumerate(scenes):
            cands = {}
            for rank, t in enumerate(terms):
                tw = words(t)
                for pos, c in enumerate(by.get((ch, f"nhwe:{t}"), [])):
                    if c["kind"] != "image" or c["n"] in used or max(c["w"] or 0, c["h"] or 0) < 1400:
                        continue
                    text = f"{c['title']} {c.get('desc', '')}"
                    if BAD.search(c["title"]) or BADID.match(str(c["id"])) or (c["w"] and c["h"] and c["w"] / c["h"] > 3.2):
                        continue
                    ttl = c["title"].lower()
                    sc = sum(3 for w in tw if w in ttl) + sum(1 for w in tw if w in text.lower()) - 0.05 * pos - 0.3 * rank
                    if sc >= 1.5 and ttl not in titles and (c["n"] not in cands or sc > cands[c["n"]][0]):
                        cands[c["n"]] = (sc, c)
            chosen = []
            for sc, c in sorted(cands.values(), key=lambda x: -x[0]):
                if len(chosen) < PER_SCENE:
                    chosen.append(c["n"]); used.add(c["n"]); titles.add(c["title"].lower())
            rows.append(chosen)
            report.append(f"- ch{ch} scene {si + 1}: {len(chosen)} pictures ({'; '.join(terms)})")
        # fill thin scenes from the chapter's leftover candidates
        pool = sorted((c for (cc, _), cs in by.items() if cc == ch for c in cs if c["kind"] == "image" and c["n"] not in used and max(c["w"] or 0, c["h"] or 0) >= 1400
                       and not BAD.search(c["title"]) and not BADID.match(str(c["id"])) and c["title"].lower() not in titles), key=lambda c: -(c["w"] or 0))
        for row in rows:
            while len(row) < 3 and pool:
                c = pool.pop(0)
                if c["n"] in used:
                    continue
                row.append(c["n"]); used.add(c["n"]); titles.add(c["title"].lower())
        # chapters with few relevant pictures (the earliest and latest universe has little to photograph): top up with
        # high-resolution real observations from the observatories, captioned with what they actually show
        need = 30 - sum(len(r) for r in rows)
        if need > 0:
            extra = sorted((c for c in db if c["kind"] == "image" and c["n"] not in used and c["source"] in ("ESA/Webb", "ESA/Hubble", "ESO", "NOIRLab")
                            and max(c["w"] or 0, c["h"] or 0) >= 2000 and not BAD.search(c["title"]) and c["title"].lower() not in titles and (c["w"] or 1) / (c["h"] or 1) <= 2.6),
                           key=lambda c: (c["chapter"] != ch, -(c["w"] or 0)))
            k = 0
            for c in extra[:need]:
                rows[k % len(rows)].append(c["n"]); used.add(c["n"]); titles.add(c["title"].lower()); k += 1
        picks[str(ch)] = rows
    json.dump(picks, open(PIPE / "picks.json", "w", encoding="utf-8"), indent=1)
    flat = [len(r) for rows in picks.values() for r in rows]
    report += ["", f"Total pictures: {sum(flat)}; scenes with fewer than 3: {sum(1 for x in flat if x < 3)}; empty scenes: {sum(1 for x in flat if x == 0)}"]
    (PIPE / "picks_report.md").write_text("\n".join(report), encoding="utf-8")
    print(report[-1])


if __name__ == "__main__":
    main()
