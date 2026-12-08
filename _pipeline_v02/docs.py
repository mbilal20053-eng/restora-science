"""Generate research source library, fact-check report, script compilation, asset manifest and credits.

Usage: python docs.py        (run after edl.py)
"""
import csv
import json
from collections import defaultdict

from common import ASSETS, EDIT, RESEARCH, SCRIPT, TITLE, VIDEO, parse_chapter
from download_assets import LIC


def tc(sec):
    sec = int(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


def research():
    claims = json.load(open(RESEARCH / "claims.json", encoding="utf-8"))
    res = {r["id"]: r for r in json.load(open(RESEARCH / "verification_results.json", encoding="utf-8"))}
    claims = sorted(claims, key=lambda c: (c["ch"], c["id"]))
    lines = ["# Scientific Sources", "", "Each claim lists every URL checked, with the passage retrieved from it. Publication date is shown when the page declares one.", ""]
    urls = {}
    rep = ["# Fact-Check Report", "", f"Video: {TITLE}", ""]
    strong = [c for c in claims if res[c["id"]]["n_support"] >= 2]
    single = [c for c in claims if res[c["id"]]["n_support"] == 1]
    none = [c for c in claims if res[c["id"]]["n_support"] == 0]
    rep += ["## Method", "",
            "1. Claims used in the script were recorded in `claims.json` with candidate sources (NASA, ESA, observatories, journals, arXiv, universities; Wikipedia only as secondary corroboration).",
            "2. `_pipeline/verify_sources.py` fetched each page and recorded a passage only when it contained all required terms.",
            "3. Passages for nuanced or recent claims were read and the script was corrected where they disagreed.",
            "", "**Limits:** automated passage matching confirms that supporting text exists on the page, not that every nuance of a sentence is proven. No external scientist has reviewed the film.", "",
            "## Result", "",
            f"- Claims tracked: **{len(claims)}**", f"- Supported by two or more retrieved sources: **{len(strong)}**",
            f"- Supported by one retrieved source: **{len(single)}**", f"- Without a retrieved supporting source: **{len(none)}**", "",
            "## Corrections made during fact-checking", "",
            "| Chapter | Draft statement | Problem | Correction |", "|---|---|---|---|",
            "| 1 | New Horizons measurements helped narrow the galaxy count | NASA's correction says those data do not constrain the number of galaxies | Removed; range stated as hundreds of billions to about two trillion |",
            "| 3 | Freeman noted a similar discrepancy in 1970 | No supporting passage could be retrieved | Sentence removed |",
            "| 4 | Ordinary matter is about a sixth of a cluster's mass | Retrieved figures suggest a smaller share | Changed to \"something like a seventh\" |",
            "| 11 | Data volume larger than any previous NASA astrophysics mission \"has returned\" | NASA states an expectation | Reworded as NASA's expectation |",
            "| 12 | Bright early galaxies \"may mostly reflect\" fast star formation | Overstated | Reworded as under study |", "",
            "## Claims supported by only one retrieved source", "", "| ID | Claim | Source |", "|---|---|---|"]
    for c in single:
        s = next(x for x in res[c["id"]]["checks"] if x["supported"])
        rep.append(f"| {c['id']} | {cell(c['claim'])} | {s['url']} |")
    if none:
        rep += ["", "## Claims without retrieved support", ""] + [f"- {c['id']}: {c['claim']}" for c in none]
    rep += ["", "## Statements presented in the film as uncertain, contested or speculative", "", "| ID | Claim | Status in film |", "|---|---|---|"]
    rep += [f"| {c['id']} | {cell(c['claim'])} | {c['status']} |" for c in claims if not c["status"].startswith("Established")]
    rep += ["", "## All claims", "", "| ID | Ch | Status | Sources supporting / checked | Claim |", "|---|---|---|---|---|"]
    rep += [f"| {c['id']} | {c['ch']} | {cell(c['status'])} | {res[c['id']]['n_support']} / {len(res[c['id']]['checks'])} | {cell(c['claim'])} |" for c in claims]
    ch = 0
    for c in claims:
        if c["ch"] != ch:
            ch = c["ch"]
            lines += [f"## Chapter {ch}: {parse_chapter(ch)[0]}", ""]
        lines += [f"### {c['id']} — {c['claim']}", f"*Status:* {c['status']}", ""]
        for s in res[c["id"]]["checks"]:
            name = s["title"] or s["url"]
            if s["supported"]:
                urls.setdefault(s["url"], (name, ch))
                lines += [f"- **{cell(name)[:140]}**", f"  - URL: {s['url']}", f"  - Published: {s['published'] or 'not declared on page'} · Accessed: {s['accessed']}",
                          f"  - Evidence: “{cell(s['evidence'])[:420]}”"]
            else:
                lines += [f"- Not counted: {s['url']} ({s['error'] or 'no matching passage found'}; accessed {s['accessed']})"]
        lines.append("")
    (RESEARCH / "scientific_sources.md").write_text("\n".join(lines), encoding="utf-8")
    (RESEARCH / "fact_check_report.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"research docs: {len(claims)} claims, {len(strong)} multi-source, {len(single)} single, {len(none)} none, {len(urls)} supporting URLs")


def script():
    out = [f"# {TITLE}", "", "RestoraScience · Video 02 · Complete narration script (facts current to 1 December 2026)", "",
           "Spoken opening: *“This is RestoraScience. Tonight, we take a slow journey across the surface of the Moon, from its bright highlands and dark seas to the quiet places where people once walked. Settle in, and let the Moon rise slowly into view.”*", ""]
    total = 0
    for n in range(1, 13):
        title, scenes = parse_chapter(n)
        w = sum(len(s["text"].split()) for s in scenes)
        total += w
        t = json.load(open(__import__("common").VOICE / f"chapter_{n:02d}/timing.json", encoding="utf-8"))
        out += [f"## Chapter {n}: {title}", "", f"*{w:,} words · {tc(t['duration'])}*", ""]
        for s in scenes:
            out += [s["text"], ""]
    out.insert(3, f"Narration: {total:,} words (numbers written out for the voice).")
    (SCRIPT / "complete_script.md").write_text("\n".join(out), encoding="utf-8")
    print("complete_script.md", total, "words")


def assets():
    recs = json.load(open(ASSETS / "assets.json", encoding="utf-8"))
    use = defaultdict(list)
    for n in range(1, 13):
        e = json.load(open(EDIT / "chapter_projects" / f"chapter_{n:02d}.json", encoding="utf-8"))
        for s in e["shots"]:
            if "asset" in s:
                use[str(s["asset"])].append((n, e["offset_seconds"] + s["start"] / 30, s))
    cols = ["asset_no", "file", "type", "title", "source_institution", "creator_credit", "source_page_url", "download_url", "licence", "licence_url",
            "commercial_youtube_use", "attribution_required", "on_screen_label", "used_in_chapter", "timestamp", "date_accessed", "modifications"]
    credits = ["# Image and Video Attribution", "",
               "Licences: ESA/Hubble, ESA/Webb, ESO and NOIRLab material is used under Creative Commons Attribution 4.0 International (https://creativecommons.org/licenses/by/4.0/). "
               "NASA material is used under NASA's media usage guidelines; its use does not imply NASA endorsement.",
               "Changes made to all items: cropped or letterboxed to 16:9, slow pan and zoom, cross-dissolves, small title and credit overlay; video clips trimmed and their original sound removed.", ""]
    rows = []
    for key, lst in sorted(use.items(), key=lambda kv: kv[1][0][1]):
        r = recs[key]
        ch, t, shot = lst[0]
        nasa = r["source"].startswith("NASA")
        lic, licurl = LIC["NASA" if nasa else r["source"]]
        mods = "16:9 framing, pan/zoom, dissolves, caption overlay" + ("; trimmed, audio removed, re-encoded" if r["kind"] == "video" else "")
        rows.append([r["n"], str(r["file"]).split(VIDEO.name)[-1].lstrip("\\/"), r["kind"], r["title"], r["source"], r["credit"], r["page"], r["download_url"], lic, licurl,
                     "Yes (editorial/educational; no endorsement implied)" if nasa else "Yes, with attribution",
                     "Credit requested by NASA" if nasa else "Required", shot.get("label", ""), ch, tc(t), r.get("accessed", ""), mods])
        credits.append(f"- `{tc(t)}` {shot['caption']} — {shot['credit']} — {r['page']}")
    diagrams = {s["name"] for n in range(1, 13)
                for s in json.load(open(EDIT / "chapter_projects" / f"chapter_{n:02d}.json", encoding="utf-8"))["shots"] if s["kind"] == "diagram"}
    with open(ASSETS / "asset_manifest.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
        extra = [
            ["MUSIC", "Assets/Music/ambient_score_ch01-12.wav", "audio", "Original ambient score", "RestoraScience", "Synthesised by _pipeline_v02/music.py", "", "", "Original work (no samples)", "", "Yes", "No", "", "all", "0:00:00", "", "none"],
            ["DIAGRAMS", "_pipeline_v02/diagrams.py", "animation", f"{len(diagrams)} original explanatory diagrams", "RestoraScience", "Drawn by _pipeline_v02/diagrams.py", "", "", "Original work", "", "Yes", "No", "Labelled schematic/illustrative on screen", "all", "", "", "none"],
            ["VOICE", "Voiceover/", "audio", "Synthetic narration", "Kokoro-82M (hexgrad), ONNX build via kokoro-onnx", "Voice blend am_michael 65% / am_onyx 35%", "https://huggingface.co/hexgrad/Kokoro-82M", "https://github.com/thewh1teagle/kokoro-onnx/releases", "Apache 2.0 (model)", "https://www.apache.org/licenses/LICENSE-2.0", "Yes", "No", "", "all", "", "", "pace 0.83, pauses, loudness"],
        ]
        w.writerows(extra)
    credits += ["", "## Original material", "", "- Explanatory diagrams, logo, title cards and ambient music: RestoraScience.", "- Narration: synthetic voice generated with Kokoro-82M (Apache 2.0)."]
    (ASSETS / "attribution_credits.md").write_text("\n".join(credits), encoding="utf-8")
    (ASSETS / "Fonts" / "README.md").write_text("Fonts used: Georgia and Segoe UI (bundled with Windows). They are used to render text and are not redistributed with this project.\n", encoding="utf-8")
    print(f"asset_manifest.csv: {len(rows)} archive assets")


if __name__ == "__main__":
    research()
    script()
    assets()
