"""Write the script document, the asset and licensing log, and the production report from measured data."""
import json

from config import ASSETS, AUDIO, CAPS, FINAL, LINES, OUTPUT, PROJECT, SCRIPT, TEXT, TITLE

BEATS = [("Hook", "0:00-0:06"), ("Core", "0:06-0:36"), ("Mystery", "0:36-0:48"), ("Closing", "0:48-0:55")]


def load(p):
    return json.load(open(p, encoding="utf-8"))


def clock(s):
    return f"0:{s:05.2f}"


def script_doc(timing, shots):
    out = [f"# Narration script: {TITLE}", "",
           "Channel: Restora Science. YouTube Short, 55 seconds, 100 words. Times are measured from the finished narration and edit.", "",
           "## Narration with timestamps", "", "| Time | Beat (planned window) | Narration | Pictures on screen |", "|---|---|---|---|"]
    windows = dict(BEATS)
    for t in timing:
        on = [s for s in shots if s["start_s"] < t["end"] and s["end_s"] > t["start"]]
        out.append(f"| {clock(t['start'])}-{clock(t['end'])} | {t['beat']} ({windows[t['beat']]}) | {t['text']} | " + ", ".join(f"shot {s['shot']}" for s in on) + " |")
    out += ["", "## Shot-by-shot visual cues", "", "| Shot | Time | Length | Picture | Purpose |", "|---|---|---|---|---|"]
    assets = {a["file"].rsplit(".", 1)[0]: a for a in load(ASSETS / "assets.json")}
    for s in shots:
        out.append(f"| {s['shot']} | {clock(s['start_s'])}-{clock(s['end_s'])} | {s['seconds']:.2f} s | {assets[s['file']]['object']} ({assets[s['file']]['telescope']}) | {s['beat']} |")
    out += ["", "Transitions: 0.40 s cross-dissolves centred on each change; 0.5 s fade from black at the start, 1.0 s fade to black at the end.",
            "Motion: slow zoom from 1.00x to 1.07x on every shot. Pictures are illustrative; none is claimed to be 1998 survey data."]
    (SCRIPT / "narration_script.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def credit_lines(shots):
    assets = {a["file"].rsplit(".", 1)[0]: a for a in load(ASSETS / "assets.json")}
    return [(s, assets[s["file"]]) for s in shots]


def licence_doc(shots):
    out = ["# Asset and licensing log", "",
           "All pictures are telescope observations or composites of observations published by NASA, ESA/Hubble or ESA/Webb. No artist's impressions, stock footage or YouTube footage are used.", "",
           "Changes to every picture: cropped or placed on a dark background for 9:16, colour grade (deeper blacks, softened highlights, vignette, shade behind captions), slow zoom, cross-dissolves, captions on top. Rotation is noted per file.", "",
           "## Pictures", ""]
    for s, a in credit_lines(shots):
        rot = f"rotated {s['rotated_degrees']} degrees clockwise" if s["rotated_degrees"] else "not rotated"
        out += [f"### {s['shot']}. {a['file']}", "",
                f"- Object: {a['object']}", f"- Telescope / mission: {a['telescope']}", f"- Title at source: {a['title']}",
                f"- Source URL: {a['page']}", f"- File downloaded from: {a['download_url']}",
                f"- Source size: {a['width']} x {a['height']} px; largest enlargement on screen {s['source_to_screen_scale_max'] * 1:.2f}x",
                f"- Licence: {a['licence']} ({a['licence_url']})", f"- Required attribution: {a['credit']}",
                f"- Used at: {clock(s['start_s'])}-{clock(s['end_s'])}; {rot}", f"- Source page checked {a['accessed']} (HTTP {a['page_status']})",
                f"- Publisher's credit record: {a['publisher_credit']} ({'matches' if a['credit_matches'] else 'differs: see production report'})",
                f"- SHA-256: {a['sha256']}", ""]
    first = next(a for s, a in credit_lines(shots) if s["file"] == "ngc1300")
    out += ["## Thumbnail and cover", "",
            f"`07_thumbnail/` uses {first['file']}: {first['credit']} ({first['licence']}). Cropped, rotated, colour-adjusted and typeset.", "",
            "## Other material", "",
            "| Item | Source | Licence |", "|---|---|---|",
            "| Narration voice | Kokoro-82M, stock voices am_onyx and am_michael (synthetic; no real person cloned) | Apache 2.0 (model) |",
            "| Ambient drone | Synthesised by `06_project/voice.py`; no samples | Original |",
            "| Caption and thumbnail font | Montserrat Bold, github.com/JulietaUla/Montserrat | SIL Open Font License 1.1 (`06_project/fonts/OFL.txt`) |", "",
            "## Notes", "",
            "- NASA media is generally not subject to US copyright. Its use must not imply endorsement.",
            "- ESA/Hubble and ESA/Webb media is CC BY 4.0: keep the credits in the video description."]
    (ASSETS / "asset_licensing_log.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def description(shots):
    seen, creds = set(), []
    for s, a in credit_lines(shots):
        publisher = a["source"] if a["source"].startswith("ESA/") else "NASA"
        line = f"{s['shot']}. {a['credit']} ({publisher}{', CC BY 4.0' if publisher != 'NASA' else ''}) {a['page']}"
        if line not in seen:
            seen.add(line)
            creds.append(line)
    return "\n".join(["Most of the universe seems to be made of something we cannot see. In 1998, two teams studying distant exploding stars found that the expansion of space is speeding up. We call the cause dark energy, and nobody yet knows what it is.", "",
                      "In the standard model of cosmology, dark energy makes up roughly 68% of the universe's energy.", "",
                      "Sources: https://science.nasa.gov/dark-energy/", "https://www.nobelprize.org/prizes/physics/2011/press-release/", "",
                      "Narration: synthetic voice. Music: original.", "",
                      "Image credits (cropped, rotated, colour graded and animated; no endorsement implied):", *creds, "",
                      "CC BY 4.0: https://creativecommons.org/licenses/by/4.0/", "",
                      "#Shorts #DarkEnergy #Space #Astronomy #RestoraScience"])


def report(shots, timing):
    qc = load(FINAL / "qc/qc_results.json")
    au = load(AUDIO / "audio_report.json")
    cap = load(CAPS / "alignment.json")["report"]
    notes = load(PROJECT / "review_notes.json")
    f, l = qc["format"], qc["loudness"]
    passed = sum(c["pass"] for c in qc["checks"])
    desc = description(shots)
    assert len(desc) <= 5000, len(desc)
    out = [f"# Production report: {TITLE}", "", "Restora Science, YouTube Short, Day 1. Nothing has been uploaded or published.", "",
           "## Result", "", f"{passed} of {len(qc['checks'])} automated checks passed on the exported files. {notes['summary']}", "",
           "## Verification metrics", "", "| Measure | Value |", "|---|---|",
           f"| Duration | {f['duration_s']:.3f} s |", f"| Resolution | {f['width']}x{f['height']} |", f"| Frame rate | 30 fps constant, {f['frames']} frames |",
           f"| Video | H.264 {f['profile']}, {f['pix_fmt']}, CRF 18, {f['video_kbps']} kb/s, fast start |",
           f"| Audio | AAC {f['sample_rate']} Hz, {f['channels']} channels, {f['audio_kbps']} kb/s measured (192 kb/s target) |",
           f"| File size | {f['size_bytes'] / 1e6:.1f} MB |",
           f"| Loudness | {l['integrated_lufs']} LUFS integrated, range {l['lra_lu']} LU |", f"| True peak | {l['true_peak_dbtp']} dBTP; {l['samples_at_full_scale']} full-scale samples |",
           f"| Ambient drone | {au['bed_relative_to_voice_db']} dB relative to the voice |",
           f"| Narration | {au['words']} words, {au['wpm_including_pauses']} words a minute including pauses ({au['wpm_while_speaking']} while speaking); pauses {min(au['pauses_s'])}-{max(au['pauses_s'])} s |",
           f"| Voice | {au['voice']}, speed {au['speed']} |",
           f"| Shots | {len(shots)} distinct pictures, {min(s['seconds'] for s in shots):.2f}-{max(s['seconds'] for s in shots):.2f} s each |",
           f"| Captions | {cap['cues']} cues of 3-5 words; {cap['words_matched_by_recogniser']}/{cap['script_words']} script words matched by speech recognition; text x {qc['captions']['bbox'][0]}-{qc['captions']['bbox'][2]}, y {qc['captions']['bbox'][1]}-{qc['captions']['bbox'][3]} |", "",
           "## All checks", "", "| Check | Result | Detail |", "|---|---|---|"]
    out += [f"| {c['check']} | {'Pass' if c['pass'] else 'FAIL'} | {str(c['detail']).replace('|', '/')} |" for c in qc["checks"]]
    out += ["", "## Frame inspection", "", "Sheets inspected: `08_final/qc/keyframes.jpg` (0, 3, 10, 20, 30, 40, 50, 54 s and the last frame), `caption_frames.jpg` (every caption), `crossfades.jpg` (every shot change), and both thumbnails.", ""]
    out += [f"- {n}" for n in notes["inspection"]]
    out += ["", "## Defects found and fixed", ""] + [f"- {n}" for n in notes["fixed"]]
    out += ["", "## Limitations", ""] + [f"- {n}" for n in notes["limitations"]]
    out += ["", "## Deliverables", ""]
    root = FINAL.parent
    for rel in ["08_final/" + OUTPUT.name, "07_thumbnail/thumbnail_1280x720.png", "07_thumbnail/shorts_cover_9x16.png", "02_script/narration_script.md", "02_script/narration_clean.txt",
                "05_captions/subtitles.srt", "05_captions/subtitles.ass", "01_research/research_sources.md", "03_assets/asset_licensing_log.md",
                "04_audio/voice_raw.wav", "04_audio/voice_master.wav", "04_audio/ambient_bed.wav", "04_audio/final_mix.wav", "06_project/build.py"]:
        assert (root / rel).is_file(), rel
        out.append(f"- `{rel}`")
    out += ["", "## YouTube publishing metadata", "", "### Title", "", "What Is Dark Energy? The Mystery Pushing the Universe Apart #Shorts", "",
            "Shorter alternative: What Is Dark Energy? #Shorts", "", f"### Description ({len(desc)} of 5000 characters)", "", "```", desc, "```", "",
            "### Tags", "", "dark energy, what is dark energy, expanding universe, accelerating universe, dark matter, cosmology, astronomy, space, universe, Type Ia supernova, Nobel Prize physics 2011, Hubble, James Webb, NASA, ESA, space documentary, relaxing science, science before sleep, Restora Science, Shorts", "",
            "### Hashtags", "", "#Shorts #DarkEnergy #Space #Astronomy #RestoraScience", "",
            "### Upload settings", "",
            "- Declare the synthetic narration in YouTube Studio's altered or synthetic content question.",
            "- Upload `05_captions/subtitles.srt` only if you want selectable captions; the captions are already burned into the picture, so showing both would duplicate them.",
            "- Cover: `07_thumbnail/shorts_cover_9x16.png`. YouTube's options for custom Shorts thumbnails vary by account; if none is offered, pick a frame.",
            "- Category: Science & Technology. Language: English. Not made for kids."]
    (FINAL / "production_report.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("report written;", passed, "/", len(qc["checks"]), "checks; description", len(desc), "characters")


def main():
    shots = load(PROJECT / "shot_plan.json")["shots"]
    timing = load(AUDIO / "timing.json")
    assert [t["text"] for t in timing] == TEXT and len(LINES) == len(timing)
    script_doc(timing, shots)
    licence_doc(shots)
    if (PROJECT / "review_notes.json").is_file() and (FINAL / "qc/qc_results.json").is_file():
        report(shots, timing)


if __name__ == "__main__":
    main()
