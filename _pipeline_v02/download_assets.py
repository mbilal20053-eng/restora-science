"""Download the selected assets from their official sources and write the asset manifest.

Usage: python download_assets.py          (resumable; re-run to retry failures)
Writes Assets/Images, Assets/Videos, asset_manifest.csv, missing_assets.csv, assets.json
"""
import csv
import datetime as dt
import html
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image, ImageDraw

from common import ASSETS, PIPE, ff
from search_assets import DJ, get

Image.MAX_IMAGE_PIXELS = None
IMG, VID = ASSETS / "Images", ASSETS / "Videos"
CLIP_SECONDS = 45
LIC = {
    "ESA/Hubble": ("CC BY 4.0", "https://esahubble.org/copyright/"),
    "ESA/Webb": ("CC BY 4.0", "https://esawebb.org/copyright/"),
    "ESO": ("CC BY 4.0", "https://www.eso.org/public/outreach/copyright/"),
    "NOIRLab": ("CC BY 4.0", "https://noirlab.edu/public/copyright/"),
    "NASA": ("NASA media usage guidelines (generally not subject to US copyright); no NASA endorsement implied", "https://www.nasa.gov/nasa-brand-center/images-and-media/"),
}
TODAY = dt.date.today().isoformat()


def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()


def slug(c):
    return f"a{c['n']:04d}_" + re.sub(r"[^A-Za-z0-9]+", "-", c["id"])[:50].strip("-")


def stream(url, path, limit_mb=300):
    tmp = path.with_suffix(path.suffix + ".part")
    with requests.get(url, stream=True, timeout=180, headers={"User-Agent": "documentary-research-client/1.0 (educational video research)"}) as r:
        r.raise_for_status()
        size = 0
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                size += len(chunk)
                if size > limit_mb << 20:
                    raise ValueError("file exceeds size limit")
                f.write(chunk)
    tmp.replace(path)


def dj_info(c):
    r = get(c["page"])
    if not r:
        raise ValueError("source page unavailable")
    t = r.text
    m = re.search(r'<div class="credit">(.*?)</div>', t, re.S)
    credit = clean(m.group(1)) if m else ""
    if not credit:
        raise ValueError("no credit line found on source page")
    d = re.search(r'<meta name="description" content="([^"]*)"', t)
    low = (credit + " " + t[t.find('class="credit"') - 200: t.find('class="credit"') + 900]).lower()
    if re.search(r"all rights reserved|cc by-nc|cc by-nd|cc by-sa|non-commercial", low):
        raise ValueError("restricted licence noted on page")
    links = re.findall(r'href="(https?://[^"]+/(?:images|videos)/(?:publicationjpg|wallpaper\d|large|screen|hd_1080_screen|hd_1080p25_screen|hd1080p25_screen|hd_and_apple|large_qt|hd1080p|hd720p25_screen|medium_podcast|medium_flash|potwmedium|ultra_hd|hd1080p30_screen)/[^"]+)"', t)
    return credit, clean(d.group(1)) if d else "", links


def fetch_image(c):
    path = IMG / (slug(c) + ".jpg")
    meta = {}
    if c.get("direct"):                     # a specific file on a NASA mission page
        url = c["direct"]
        raw = IMG / (slug(c) + "_download" + url[url.rfind("."):])
        if not raw.exists():
            stream(url, raw, 120)
        with Image.open(raw) as im:
            rgba = im.convert("RGBA")
            flat = Image.new("RGB", rgba.size, (0, 0, 0))
            flat.paste(rgba, (0, 0), rgba)
            for corner in ((0, 0), (flat.width - 1, 0), (0, flat.height - 1), (flat.width - 1, flat.height - 1)):
                if min(flat.getpixel(corner)) > 235:          # white page background around an all-sky oval
                    ImageDraw.floodfill(flat, corner, (6, 10, 20), thresh=24)
            flat.save(path, quality=94)
        return {"credit": c["creator"], "description": c["title"], "licence_key": "NASA", "file": str(path), "download_url": url, "w": flat.width, "h": flat.height}
    if c["source"] == "NASA Image and Video Library":
        desc, cred = c.get("desc", ""), c.get("creator", "")
        if re.search(r"©|copyright|all rights reserved", desc + cred, re.I):
            raise ValueError("copyright notice in NASA record")
        meta = {"credit": cred if cred else f"NASA/{c.get('center', '')}".rstrip("/"), "description": desc, "licence_key": "NASA"}
        if cred and "nasa" not in cred.lower():
            meta["credit"] = f"NASA / {cred}"
        r = get(f"https://images-api.nasa.gov/asset/{requests.utils.quote(c['id'])}")
        urls = [i["href"] for i in r.json()["collection"]["items"]] if r else []
        pick = next((u for key in ("~large.", "~orig.") for u in urls if key in u and u.lower().endswith((".jpg", ".jpeg", ".png"))), None)
        url = (pick or c.get("large") or c["thumb"]).replace("http://", "https://")
    else:
        credit, desc, links = dj_info(c)
        meta = {"credit": credit, "description": desc, "licence_key": c["source"]}
        url = next((u for key in ("/publicationjpg/", "/wallpaper5/", "/large/", "/screen/") for u in links if key in u and u.lower().endswith(".jpg")), None)
        if not url:
            raise ValueError("no downloadable JPEG listed")
    if not path.exists():
        stream(url.replace(" ", "%20"), path, 120)
    with Image.open(path) as im:
        w, h = im.size
        if max(w, h) > 5000:
            im.draft("RGB", (4400, 4400))
            small = im.convert("RGB")
            small.thumbnail((4400, 4400))
            orig = path.with_name(path.stem + "_original.jpg")
            path.rename(orig)
            small.save(path, quality=94)
            w, h = small.size
    return {**meta, "file": str(path), "download_url": url, "w": w, "h": h}


def probe(path):
    r = subprocess.run([ff("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(path)], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def fetch_video(c, start=None):
    path = VID / (slug(c) + ".mp4")
    if c["source"] == "NASA Image and Video Library":
        desc, cred = c.get("desc", ""), c.get("creator", "")
        if re.search(r"©|copyright|all rights reserved", desc + cred, re.I):
            raise ValueError("copyright notice in NASA record")
        meta = {"credit": f"NASA/{c.get('center', '')}".rstrip("/") + (f" / {cred}" if cred else ""), "description": desc, "licence_key": "NASA"}
        r = get(f"https://images-assets.nasa.gov/video/{requests.utils.quote(c['id'])}/collection.json")
        urls = r.json() if r else []
        url = next((u for key in ("~large.mp4", "~medium.mp4", "~orig.mp4") for u in urls if u.endswith(key)), None)
    elif c["source"] == "NASA Scientific Visualization Studio":
        r = get(f"https://svs.gsfc.nasa.gov/api/{c['id']}")
        if not r:
            raise ValueError("SVS record unavailable")
        j = r.json()
        found = []

        def walk(x):
            if isinstance(x, dict):
                u = str(x.get("url", ""))
                if re.search(r"\.(mp4|webm|mov)$", u) and "prores" not in u.lower() and (x.get("width") or 0) <= 1920:
                    found.append(((x.get("width") or 0), {".mp4": 2, ".webm": 1, ".mov": 0}[u[u.rfind("."):]], u))
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(j.get("media_groups", []))
        found.sort(reverse=True)
        url = found[0][2] if found and found[0][0] >= 960 else None
        people = "; ".join(q["name"] for cr in j.get("credits", []) for q in cr.get("people", []))[:160]
        meta = {"credit": "NASA's Scientific Visualization Studio" + (f" / {people}" if people else ""),
                "description": re.sub(r"<[^>]+>", " ", j.get("description", ""))[:900], "licence_key": "NASA"}
    else:
        credit, desc, links = dj_info(c)
        meta = {"credit": credit, "description": desc, "licence_key": c["source"]}
        url = next((u for key in ("/hd_1080_screen/", "/hd1080p25_screen/", "/hd_1080p25_screen/", "/hd1080p30_screen/", "/hd_and_apple/", "/large_qt/", "/hd1080p/", "/hd720p25_screen/", "/medium_podcast/", "/ultra_hd/", "/medium_flash/", "/potwmedium/")
                    for u in links if key in u and re.search(r"\.(mp4|m4v|mov)$", u)), None)
        if not url:
            url = next((u for u in links if re.search(r"\.(mp4|m4v)$", u) and "fulldome" not in u and "vr" not in u.split("/")[-2]), None)
    if not url:
        raise ValueError("no downloadable video listed")
    url = url.replace("http://", "https://").replace(" ", "%20")
    if not path.exists():
        raw = VID / (slug(c) + "_download" + url[url.rfind("."):])
        if not raw.exists():
            stream(url, raw, 700)
        w, h, dur = probe(raw)
        ss = start if start is not None else (min(14.0, max(0.0, dur - CLIP_SECONDS)) if c["id"].startswith(("KSC", "JPL")) else min(3.0, max(0.0, dur - CLIP_SECONDS)))
        cmd = [ff(), "-y", "-v", "error", "-ss", f"{ss:.2f}", "-i", str(raw), "-t", str(CLIP_SECONDS), "-an",
               "-vf", "scale='min(1920,iw)':-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(path)]
        subprocess.run(cmd, check=True)
        meta["clip_start"] = ss
    w, h, dur = probe(path)
    return {**meta, "file": str(path), "download_url": url, "w": w, "h": h, "duration": dur}


def main():
    db = {c["n"]: c for c in json.load(open(ASSETS / "_candidates/candidates.json", encoding="utf-8"))["items"]}
    picks = json.load(open(PIPE / "picks.json", encoding="utf-8"))
    used = [(int(ch), si, p) for ch, sc in picks.items() for si, row in enumerate(sc) for p in row]
    names = [p for _, _, p in used]
    dups = {p for p in names if names.count(p) > 1}
    if dups:
        sys.exit(f"duplicate picks: {dups}")
    cache = ASSETS / "assets.json"
    done = json.load(open(cache, encoding="utf-8")) if cache.exists() else {}
    failed = {}

    def one(item):
        ch, si, n = item
        c = db[n]
        try:
            if str(n) in done and __import__("os").path.exists(done[str(n)]["file"]):
                rec = done[str(n)]
            else:
                rec = (fetch_video if c["kind"] == "video" else fetch_image)(c)
                rec["accessed"] = TODAY
            rec.update(n=n, kind=c["kind"], title=clean(c["title"]), source=c["source"], page=c["page"], chapter=ch, scene=si)
            done[str(n)] = rec
            print(f"ok {n} ch{ch}", flush=True)
        except Exception as e:
            done.pop(str(n), None)
            failed[n] = (ch, si, c, f"{type(e).__name__}: {str(e)[:200]}")
            print(f"FAIL {n} ch{ch} {c['source']} {c['kind']}: {str(e)[:160]}", flush=True)

    todo = [u for u in used if isinstance(u[2], int)]
    unknown = [n for _, _, n in todo if n not in db]
    if unknown:
        sys.exit(f"unknown candidate ids: {unknown}")
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, [u for u in todo if db[u[2]]["kind"] == "image"]))
    json.dump(done, open(cache, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for u in todo:  # videos one at a time: transcoding is CPU bound
        if db[u[2]]["kind"] == "video":
            one(u)
            json.dump(done, open(cache, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump(done, open(cache, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(ASSETS / "missing_assets.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["asset_no", "chapter", "scene", "title", "source_page", "reason"])
        for n, (ch, si, c, why) in sorted(failed.items()):
            w.writerow([n, ch, si + 1, clean(c["title"]), c["page"], why])
    print(f"downloaded {len(done)}  failed {len(failed)}")


if __name__ == "__main__":
    main()
