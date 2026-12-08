"""Search official archives for visual candidates and build numbered contact sheets for review.

Sources: NASA Image and Video Library, NASA SVS, ESA/Hubble, ESA/Webb, ESO, NOIRLab.
Query syntax in queries.json:  "n:term" NASA, "h:term" ESA/Hubble, "w:term" ESA/Webb,
"e:term" ESO, "l:term" NOIRLab, "s:term" NASA SVS. Several letters search several sources.

Usage: python search_assets.py [chapter ...]
"""
import hashlib
import html
import io
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image, ImageDraw, ImageFont

from common import ASSETS, PIPE

H = {"User-Agent": "documentary-research-client/1.0 (educational video research)"}
CAND = ASSETS / "_candidates"
THUMBS = CAND / "thumbs"
SHEETS = CAND / "sheets"
for d in (THUMBS, SHEETS):
    d.mkdir(parents=True, exist_ok=True)

DJ = {"h": "https://esahubble.org", "w": "https://esawebb.org", "e": "https://www.eso.org/public", "l": "https://noirlab.edu/public"}
DJNAME = {"h": "ESA/Hubble", "w": "ESA/Webb", "e": "ESO", "l": "NOIRLab"}
S = requests.Session()
S.headers.update(H)


def get(url, **kw):
    for i in range(3):
        try:
            r = S.get(url, timeout=60, **kw)
            if r.status_code == 200:
                return r
            if r.status_code in (403, 404):
                return None
        except requests.RequestException:
            pass
        time.sleep(1.5 * (i + 1))
    return None


def dj_search(src, q, limit):
    base = DJ[src]
    out, seen = [], set()
    for field in ("title", "description"):
        r = get(f"{base}/images/archive/search/", params={field: q})
        if not r:
            continue
        for m in re.finditer(r"id: '([^']+)',\s*title: '((?:\\'|[^'])*)',\s*width: (\d+),\s*height: (\d+),\s*src: '([^']+)'", r.text):
            iid, title, w, h, thumb = m.groups()
            w, h = int(w), int(h)
            if iid in seen or w < 1100 or not 0.55 <= w / h <= 3.2:
                continue
            seen.add(iid)
            page = f"{base}/images/{iid}/"
            out.append({"key": f"{src}:{iid}", "source": DJNAME[src], "id": iid, "kind": "image",
                        "title": html.unescape(title.replace("\\'", "'")), "w": w, "h": h,
                        "thumb": thumb if thumb.startswith("http") else base.split("/public")[0] + thumb, "page": page})
            if len(out) >= limit:
                return out
    return out


def nasa_search(q, limit):
    r = get("https://images-api.nasa.gov/search", params={"q": q, "media_type": "image", "page_size": 40})
    out = []
    if not r:
        return out
    for it in r.json()["collection"]["items"]:
        d = it["data"][0]
        iid = d["nasa_id"]
        links = [l for l in it.get("links", []) if l.get("href", "").lower().split("?")[0].endswith((".jpg", ".png", ".jpeg"))]
        if not links:
            continue
        sizes = [l for l in links if l.get("width")]
        big = max(sizes, key=lambda l: l["width"]) if sizes else None
        w, h = (big["width"], big.get("height", 0)) if big else (0, 0)
        if w and (w < 1000 or not h or not 0.55 <= w / h <= 3.2):
            continue
        thumb = next((l["href"] for l in links if "~thumb" in l["href"]), links[-1]["href"])
        desc = d.get("description", "")
        out.append({"key": f"n:{iid}", "source": "NASA Image and Video Library", "id": iid, "kind": "image",
                    "title": d.get("title", ""), "w": w, "h": h, "thumb": thumb,
                    "page": f"https://images.nasa.gov/details/{requests.utils.quote(iid)}",
                    "desc": desc[:600], "center": d.get("center", ""), "date": d.get("date_created", "")[:10],
                    "creator": d.get("secondary_creator", "") or d.get("photographer", ""),
                    "large": big["href"] if big else ""})
        if len(out) >= limit:
            break
    return out


def svs_search(q, limit):
    r = get("https://svs.gsfc.nasa.gov/api/search/", params={"search": q, "limit": 12})
    out = []
    if not r:
        return out
    for res in r.json().get("results", []):
        det = get(f"https://svs.gsfc.nasa.gov/api/{res['id']}")
        if not det:
            continue
        d = det.json()
        img = (d.get("main_image") or {}).get("url")
        if not img:
            continue
        out.append({"key": f"s:{res['id']}", "source": "NASA Scientific Visualization Studio", "id": str(res["id"]),
                    "kind": "video", "title": res["title"], "w": 1920, "h": 1080, "thumb": img,
                    "page": f"https://svs.gsfc.nasa.gov/{res['id']}/", "desc": res.get("description", "")[:900],
                    "date": res.get("release_date", "")[:10], "result_type": res.get("result_type", "")})
        if len(out) >= limit:
            break
    return out


SKIPVID = re.compile(r"(hubblecast|esocast|webbcast|noirlabcast|cast \d|briefing|news conference|live launch|coverage|interview|trailer|podcast|q&a|this week|flash talk|press conference|talk|webinar|episode|chile chill)", re.I)


def dj_video(src, q, limit):
    base = DJ[src]
    out, seen = [], set()
    for field in ("title", "description"):
        r = get(f"{base}/videos/archive/search/", params={field: q})
        if not r:
            continue
        for m in re.finditer(r'data-title="([^"]*)"\s+data-url="/(?:public/)?videos/([^/"]+)/"[^>]*>.{0,200}?<img src="([^"]+)"', r.text, re.S):
            title, vid, th = m.groups()
            title = html.unescape(title)
            if vid in seen or SKIPVID.search(title):
                continue
            seen.add(vid)
            out.append({"key": f"v{src}:{vid}", "source": DJNAME[src], "id": vid, "kind": "video", "title": title, "w": 0, "h": 0,
                        "thumb": th if th.startswith("http") else base.split("/public")[0] + th, "page": f"{base}/videos/{vid}/"})
            if len(out) >= limit:
                return out
    return out


def nasa_video(q, limit):
    r = get("https://images-api.nasa.gov/search", params={"q": q, "media_type": "video", "page_size": 30})
    out = []
    if not r:
        return out
    for it in r.json()["collection"]["items"]:
        d = it["data"][0]
        if SKIPVID.search(d.get("title", "")):
            continue
        iid = d["nasa_id"]
        th = next((l["href"] for l in it.get("links", []) if "~medium" in l.get("href", "")), None) or next((l["href"] for l in it.get("links", []) if l.get("href", "").endswith(".jpg")), None)
        if not th:
            continue
        out.append({"key": f"vn:{iid}", "source": "NASA Image and Video Library", "id": iid, "kind": "video", "title": d.get("title", ""), "w": 0, "h": 0,
                    "thumb": th.replace(" ", "%20"), "page": f"https://images.nasa.gov/details/{requests.utils.quote(iid)}",
                    "desc": d.get("description", "")[:900], "center": d.get("center", ""), "date": d.get("date_created", "")[:10],
                    "creator": d.get("secondary_creator", "") or d.get("photographer", "")})
        if len(out) >= limit:
            break
    return out


def run_query(spec):
    letters, q = spec.split(":", 1)
    out = []
    if letters.startswith("v"):
        for c in letters[1:]:
            out += nasa_video(q, 6) if c == "n" else dj_video(c, q, 5)
        return out
    per = 5 if len(letters) > 1 else 9
    for c in letters:
        if c == "n":
            out += nasa_search(q, per + 1)
        elif c == "s":
            out += svs_search(q, min(per, 6))
        else:
            out += dj_search(c, q, per)
    return out


def thumb(c):
    p = THUMBS / (hashlib.sha1(c["key"].encode()).hexdigest()[:16] + ".jpg")
    if not p.exists():
        r = get(c["thumb"])
        if not r:
            return None
        try:
            im = Image.open(io.BytesIO(r.content)).convert("RGB")
        except Exception:
            return None
        im.thumbnail((520, 360))
        im.save(p, quality=85)
    return p


def sheet(items, path, header):
    cols, rows, tw, th, lab = 6, 6, 260, 160, 30
    canvas = Image.new("RGB", (cols * tw, rows * (th + lab) + 24), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("segoeui.ttf", 11)
    bold = ImageFont.truetype("segoeuib.ttf", 17)
    d.text((6, 1), header, fill=(0, 0, 0), font=bold)
    for i, c in enumerate(items):
        x, y = (i % cols) * tw, (i // cols) * (th + lab) + 24
        im = Image.open(c["_thumb"])
        im.thumbnail((tw - 4, th))
        canvas.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        tag = ("VIDEO " if c["kind"] == "video" else "") + c["source"].replace("NASA Image and Video Library", "NASA").replace("NASA Scientific Visualization Studio", "SVS")
        d.rectangle([x, y, x + 44, y + 22], fill=(255, 235, 0))
        d.text((x + 3, y), str(c["n"]), fill=(0, 0, 0), font=bold)
        d.text((x + 3, y + th + 1), c["title"][:44], fill=(0, 0, 0), font=font)
        d.text((x + 3, y + th + 14), f"{tag} {c['w']}x{c['h']}" if c["w"] else tag, fill=(90, 90, 90), font=font)
    canvas.save(path, quality=88)


def main(chapters):
    queries = json.load(open(PIPE / "queries.json", encoding="utf-8"))
    cpath = CAND / "candidates.json"
    db = json.load(open(cpath, encoding="utf-8")) if cpath.exists() else {"next": 1, "items": [], "done_queries": []}
    known = {c["key"] for c in db["items"]}
    for ch in chapters:
        todo = [q for q in queries[str(ch)] if f"{ch}|{q}" not in db["done_queries"]]
        with ThreadPoolExecutor(5) as ex:
            results = list(ex.map(run_query, todo))
        new = []
        for q, res in zip(todo, results):
            kept = 0
            for c in res:
                if c["key"] not in known:
                    known.add(c["key"])
                    c.update(chapter=ch, query=q)
                    new.append(c)
                    kept += 1
            db["done_queries"].append(f"{ch}|{q}")
            print(f"ch{ch} {q!r}: {len(res)} found, {kept} new", flush=True)
        with ThreadPoolExecutor(8) as ex:
            for c, p in zip(new, ex.map(thumb, new)):
                if p:
                    c["n"] = db["next"]
                    db["next"] += 1
                    c["_thumb"] = str(p)
                    db["items"].append(c)
        json.dump(db, open(cpath, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        mine = [c for c in db["items"] if c["chapter"] == ch and c["_thumb"] and c in new]
        start = len(list(SHEETS.glob(f"ch{ch:02d}_*.jpg")))
        for i in range(0, len(mine), 36):
            p = SHEETS / f"ch{ch:02d}_{start + i // 36 + 1:02d}.jpg"
            sheet(mine[i:i + 36], p, f"Chapter {ch} candidates  #{mine[i]['n']}-#{mine[min(i + 35, len(mine) - 1)]['n']}")
            print("sheet", p.name, flush=True)
        print(f"ch{ch}: {len(mine)} new candidates", flush=True)


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or range(1, 13))
