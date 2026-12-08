"""Fetch each source URL for each claim and extract the supporting sentence.

Usage: python verify_sources.py claims.json results.json [--only ID,ID]
A claim is "SUPPORTED" by a source only if one passage on the fetched page
contains every required keyword pattern. Nothing is marked verified otherwise.
"""
import datetime as dt
import html
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

UA = "documentary-research-client/1.0 (educational fact checking)"
CACHE = {}


def fetch(url):
    if url in CACHE:
        return CACHE[url]
    out = {"status": None, "text": "", "published": "", "title": "", "error": ""}
    for attempt in range(2):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=40)
            out["status"] = r.status_code
            if r.status_code != 200:
                out["error"] = f"HTTP {r.status_code}"
                break
            if "pdf" in r.headers.get("content-type", ""):
                out["error"] = "PDF (not text-extracted)"
                break
            r.encoding = r.encoding if r.encoding and r.encoding.lower() != "iso-8859-1" else "utf-8"
            raw = r.text
            m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
            out["title"] = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""
            for pat in (
                r'article:published_time"\s+content="([^"]+)"',
                r'"datePublished"\s*:\s*"([^"]+)"',
                r'name="citation_date"\s+content="([^"]+)"',
                r'name="citation_publication_date"\s+content="([^"]+)"',
                r'article:modified_time"\s+content="([^"]+)"',
            ):
                m = re.search(pat, raw)
                if m:
                    out["published"] = m.group(1)[:10]
                    break
            meta = " ".join(re.findall(r'<meta[^>]+(?:name|property)="(?:description|citation_abstract|og:description)"[^>]+content="([^"]*)"', raw))
            body = re.sub(r"<(script|style|noscript|svg)\b.*?</\1>", " ", raw, flags=re.S | re.I)
            body = re.sub(r"</(p|li|h\d|tr|div|blockquote)>", ". ", body, flags=re.I)
            body = re.sub(r"<[^>]+>", " ", body)
            text = html.unescape(meta + " . " + body)
            text = re.sub(r"\s+", " ", text)
            out["text"] = re.sub(r"(\s*\.\s*){2,}", ". ", text)
            break
        except Exception as e:  # network errors are recorded, not hidden
            out["error"] = f"{type(e).__name__}: {str(e)[:120]}"
            time.sleep(2)
    CACHE[url] = out
    return out


def passages(text):
    s = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text)
    for i in range(len(s)):
        yield s[i]
    for i in range(len(s) - 1):
        yield s[i] + " " + s[i + 1]
    for i in range(len(s) - 2):
        yield " ".join(s[i:i + 3])


def find(text, keys):
    pats = [re.compile(k, re.I) for k in keys]
    for p in passages(text):
        if len(p) <= 700 and all(x.search(p) for x in pats):
            return p.strip()
    return ""


def check(claim):
    res = {**claim, "checks": []}
    for url in claim["urls"]:
        f = fetch(url)
        ev = find(f["text"], claim["keys"]) if f["text"] else ""
        res["checks"].append({
            "url": url, "title": f["title"], "published": f["published"], "status": f["status"],
            "error": f["error"], "supported": bool(ev), "evidence": ev,
            "accessed": dt.date.today().isoformat(),
        })
    res["n_support"] = sum(c["supported"] for c in res["checks"])
    return res


if __name__ == "__main__":
    claims = json.load(open(sys.argv[1], encoding="utf-8"))
    old = {}
    if "--only" in sys.argv:
        old = {r["id"]: r for r in json.load(open(sys.argv[2], encoding="utf-8"))}
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
        todo = [c for c in claims if c["id"] in only]
    else:
        todo = claims
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(check, todo):
            old[r["id"]] = r
    results = [old[c["id"]] for c in claims if c["id"] in old]
    json.dump(results, open(sys.argv[2], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for r in results:
        if r["id"] in {c["id"] for c in todo}:
            bad = "; ".join(f"{c['url'][:60]} [{c['error'] or 'nomatch'}]" for c in r["checks"] if not c["supported"])
            print(f"{r['id']} support={r['n_support']}/{len(r['urls'])} {'' if r['n_support'] >= 2 else '| ' + bad}")
