"""Report video shots that are longer than their source footage (would freeze on the last frame)."""
import json

from common import ASSETS, EDIT, FPS, PIPE, N

assets = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
ov = json.load(open(PIPE / "overrides.json", encoding="utf-8"))
for ch in range(1, N + 1):
    e = json.load(open(EDIT / f"chapter_projects/chapter_{ch:02d}.json", encoding="utf-8"))
    for s in e["shots"]:
        if s["kind"] != "video":
            continue
        o = ov.get(str(s["asset"]), {})
        dur = assets[str(s["asset"])]["duration"]
        avail = int((min(o.get("se", dur), dur) - s.get("ss", 0)) * FPS)
        short = (s["end"] - s["start"]) - avail
        # footage past the trim point (se) still plays during the 36-frame dissolve if the file has it
        file_avail = int((dur - s.get("ss", 0)) * FPS)
        frozen = (s["end"] - s["start"]) - file_avail
        if short > 0 or frozen > 0:
            print(f"ch{ch} scene {s['scene'] + 1} asset {s['asset']} on screen {(s['end'] - s['start']) / FPS:.1f}s, trimmed footage {avail / FPS:.1f}s, frozen outside dissolve {max(0, frozen) / FPS:.1f}s")
