"""Download the 15 selected observations at the highest practical resolution into 03_assets/raw and
record each source page's current credit and licence evidence."""
import datetime as dt, html, json, re, sys
from pathlib import Path
import requests
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "03_assets/raw"
CATALOGUE = ROOT.parents[1] / "Video_01_The_Dark_Universe/Assets/assets.json"   # earlier research catalogue
UA = {"User-Agent": "documentary-research-client/1.0 (educational video research)"}
# catalogue number -> (short name, object, telescope / mission)
PICK = {
    1147: ("spiral_amongst_thousands", "Spiral galaxy in a field of distant galaxies", "James Webb Space Telescope"),
    503: ("abell_s1063", "Galaxy cluster Abell S1063", "James Webb Space Telescope"),
    692: ("sn1994d", "Supernova 1994D in galaxy NGC 4526", "Hubble Space Telescope"),
    700: ("kepler_remnant", "Kepler's supernova remnant (X-ray)", "Chandra X-ray Observatory"),
    360: ("edge_on_supernova_host", "Edge-on galaxy IC 755, host of supernova 1999an", "Hubble Space Telescope"),
    99: ("distant_spiral_virgo", "Spiral galaxy in Virgo", "Hubble Space Telescope"),
    247: ("flaky_disc_galaxy", "Spiral galaxy seen at an angle", "Hubble Space Telescope"),
    333: ("ngc1300", "Barred spiral galaxy NGC 1300", "Hubble Space Telescope"),
    450: ("knots_and_bursts", "Elliptical and spiral galaxy pair", "Hubble Space Telescope"),
    117: ("cluster_portrait", "Galaxy cluster", "Hubble Space Telescope"),
    499: ("ngc1052_df2", "Diffuse galaxy NGC 1052-DF2", "Hubble Space Telescope"),
    954: ("isolated_galaxy", "An isolated galaxy", "Hubble Space Telescope"),
    105: ("antennae", "The Antennae galaxies", "Chandra, Hubble and Spitzer"),
    541: ("einstein_ring", "Gravitationally lensed ring around a galaxy", "Hubble Space Telescope"),
    586: ("webb_first_deep_field", "Galaxy cluster SMACS 0723 (Webb's First Deep Field)", "James Webb Space Telescope"),
}

def variants(r):
    u = r["download_url"]
    if "cdn.esa" in u:
        base = re.sub(r"/(wallpaper5|publicationjpg|screen|large)/", "/{}/", u)
        return [base.format("large"), base.format("publicationjpg"), u]
    return [re.sub(r"~(large|medium)\.", "~orig.", u), u]

def main():
    cat = json.load(open(CATALOGUE, encoding="utf-8"))
    out = []
    for n, (name, obj, tel) in PICK.items():
        r = cat[str(n)]
        page = requests.get(r["page"], headers=UA, timeout=60)
        dest = RAW / f"{name}.jpg"
        used = None
        for url in variants(r):
            if dest.exists():
                used = used or url; break
            with requests.get(url, headers=UA, timeout=240, stream=True) as g:
                size = int(g.headers.get("content-length") or 0)
                if g.status_code != 200 or size > 90 << 20 or "image" not in g.headers.get("content-type", ""):
                    continue
                tmp = dest.with_suffix(".part")
                with open(tmp, "wb") as f:
                    for chunk in g.iter_content(1 << 20): f.write(chunk)
                tmp.replace(dest); used = url; break
        if not dest.exists(): raise SystemExit(f"download failed {n}")
        w, h = Image.open(dest).size
        raw = page.content.decode("utf-8", "replace")
        m = re.search(r'<div class="credit">(.*?)</div>', raw, re.S)
        seen = re.sub(r"\s+([,.)])", r"\1", re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))))).strip() if m else ""
        esa = r["source"].startswith("ESA/")
        out.append({"n": n, "file": dest.name, "object": obj, "telescope": tel, "source": r["source"], "title": r["title"], "page": r["page"], "download_url": used,
                    "width": w, "height": h, "bytes": dest.stat().st_size, "credit": re.sub(r"\s+([,.)])", r"\1", r["credit"]).strip(),
                    "page_status": page.status_code, "page_credit_seen": seen,
                    "licence": "CC BY 4.0" if esa else "NASA media usage guidelines (generally not subject to US copyright)",
                    "licence_url": ("https://esawebb.org/copyright/" if "Webb" in r["source"] else "https://esahubble.org/copyright/") if esa else "https://www.nasa.gov/nasa-brand-center/images-and-media/",
                    "accessed": dt.date.today().isoformat()})
        print(n, name, w, h, round(dest.stat().st_size / 1e6, 1), "MB", page.status_code, used.split("/")[-2], "|", out[-1]["page_credit_seen"][:110])
    for u in sorted({o["licence_url"] for o in out}):
        t = requests.get(u, headers=UA, timeout=60)
        body = t.content.decode("utf-8", "replace")
        print("licence page", t.status_code, u, "| mentions CC BY 4.0:", "Creative Commons Attribution 4.0" in body, "| NASA 'not subject to copyright':", "not subject to copyright" in body.lower())
    json.dump(out, open(ROOT / "03_assets/assets.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)

if __name__ == "__main__":
    main()
