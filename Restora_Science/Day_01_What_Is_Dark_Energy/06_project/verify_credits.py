"""Re-check each picture's credit against its publisher (ESA page credit block, or NASA's image API)."""
import html, json, re, hashlib
import requests
from config import ASSETS, RAW

UA = {"User-Agent": "documentary-research-client/1.0 (educational video research)"}


def squash(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def main():
    assets = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
    listed = {a["file"] for a in assets}
    extra = sorted({p.name for p in RAW.iterdir()} - listed)
    for a in assets:
        if a["source"].startswith("ESA/"):
            raw = requests.get(a["page"], headers=UA, timeout=60).content.decode("utf-8", "replace")
            m = re.search(r'<div class="credit">(.*?)</div>', raw, re.S)
            found = html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))) if m else ""
        else:
            nid = a["page"].rstrip("/").split("/")[-1]
            d = requests.get("https://images-api.nasa.gov/search", params={"nasa_id": nid}, headers=UA, timeout=60).json()["collection"]["items"][0]["data"][0]
            found = d.get("secondary_creator") or d.get("photographer") or d.get("center", "")
        a["publisher_credit"] = re.sub(r"\s+([,.)])", r"\1", re.sub(r"\s+", " ", found)).strip()
        a["credit_matches"] = bool(a["publisher_credit"]) and squash(a["publisher_credit"]) == squash(a["credit"])
        a["sha256"] = hashlib.sha256((RAW / a["file"]).read_bytes()).hexdigest()
        print("match " if a["credit_matches"] else "DIFF  ", a["file"], "| log:", a["credit"], "| publisher:", a["publisher_credit"])
    json.dump(assets, open(ASSETS / "assets.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("files in raw/ not in log:", extra)


if __name__ == "__main__":
    main()
