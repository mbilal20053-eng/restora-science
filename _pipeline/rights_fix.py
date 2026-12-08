"""Rights clean-up: remove items whose primary rights holder is not clearly NASA or a CC BY publisher.

Removed: ESA-owned material distributed through NASA, SpaceX-credited material, and third-party
photographer images on partner pages.  Replacements are NASA COBE/WMAP images or CC BY items.
Registers the direct NASA files as candidates, then records the removals for make_overrides.py.
"""
import json

from common import ASSETS, PIPE

cpath = ASSETS / "_candidates/candidates.json"
db = json.load(open(cpath, encoding="utf-8"))
have = {c["n"] for c in db["items"]}
NEW = [
    (9001, "https://assets.science.nasa.gov/content/dam/science/missions/wmap/ilc_9yr_moll4096.png", "WMAP nine-year map of the cosmic microwave background", "NASA / WMAP Science Team", "https://science.nasa.gov/mission/wmap/wmap-overview/"),
    (9002, "https://www.nasa.gov/wp-content/uploads/2013/06/403322main-cobeallsky-full.jpg", "COBE all-sky view of the microwave background", "NASA / COBE Science Team", "https://science.nasa.gov/mission/cobe/"),
    (9003, "https://science.nasa.gov/wp-content/uploads/2023/06/990295-cobe-sat2000.png", "The COBE satellite", "NASA", "https://science.nasa.gov/mission/cobe/"),
    (9004, "https://science.nasa.gov/wp-content/uploads/2020/09/cobe-640x480-1.png", "NASA’s Cosmic Background Explorer, COBE", "NASA", "https://science.nasa.gov/mission/cobe/"),
    (9005, "https://science.nasa.gov/wp-content/uploads/2024/06/cobe-in-cleanroom-16x9-1.jpg", "COBE in the clean room", "NASA", "https://science.nasa.gov/mission/cobe/"),
]
for n, url, title, credit, page in NEW:
    if n not in have:
        db["items"].append({"key": f"d:{n}", "source": "NASA Image and Video Library", "id": f"direct-{n}", "kind": "image", "title": title, "w": 0, "h": 0,
                            "thumb": url, "page": page, "direct": url, "creator": credit, "chapter": 0, "n": n, "_thumb": ""})
json.dump(db, open(cpath, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

REMOVE = [151, 1018, 1172, 154, 155, 156, 157, 158, 486, 983, 984, 523, 1080, 740, 743, 103, 201, 446, 990, 988, 1124, 491]
ROWS = [
    (1, 12, ["D:composition", 140]), (2, 14, [9002, 9003]), (4, 8, ["D:cmb_timeline", 9004]), (4, 9, [484, 9005]), (4, 10, ["D:acoustic"]),
    (10, 7, [9001, 488]), (7, 9, [738, 1245]), (10, 15, [1292, 534, 1441]), (10, 6, [969, 27]),
]
json.dump({"remove": REMOVE, "rows": ROWS}, open(PIPE / "rights.json", "w"), indent=1)
print("registered", len(NEW), "direct NASA files; removing", len(REMOVE))
