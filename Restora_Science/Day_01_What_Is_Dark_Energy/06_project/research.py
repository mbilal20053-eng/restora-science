"""Fetch each primary source, confirm the quoted passage is on the page, and write the research log."""
import datetime as dt
import html
import json
import re

import requests

from config import RESEARCH

UA = {"User-Agent": "documentary-research-client/1.0 (educational fact checking)"}
NASA_DE = "https://science.nasa.gov/dark-energy/"
PRESS = "https://www.nobelprize.org/prizes/physics/2011/press-release/"
POPULAR = "https://www.nobelprize.org/prizes/physics/2011/popular-information/"
EUCLID = "https://sci.esa.int/web/euclid/-/42267-science"
PLANCK = "https://sci.esa.int/web/planck/-/51557-planck-new-cosmic-recipe"
ROMAN_DE = "https://science.nasa.gov/mission/roman-space-telescope/dark-energy/"

# (id, claim, figure, organisation, url, [exact passages], where it is used)
CLAIMS = [
    ("R01", "The expansion of the universe is accelerating; the discovery earned the 2011 Nobel Prize in Physics.", "Nobel Prize 2011", "Nobel Prize Outreach", PRESS,
     ["for the discovery of the accelerating expansion of the Universe through observations of distant supernovae"], "Lines 6-7"),
    ("R02", "Two teams did the work: the Supernova Cosmology Project (Saul Perlmutter) and the High-z Supernova Search Team (Brian Schmidt, with Adam Riess).", "2 teams, 3 laureates", "Nobel Prize Outreach", POPULAR,
     ["Saul Perlmutter headed one of the two research teams, the Supernova Cosmology Project", "High-z Supernova Search Team, in which Adam Riess was to play a crucial role"], "Line 3"),
    ("R03", "The result came in 1998, from observations of distant supernovae.", "1998", "NASA Science", NASA_DE,
     ["in 1998, everything changed when two different teams of astronomers observing far-off supernovae"], "Line 3"),
    ("R04", "Astronomers had expected gravity to slow the expansion.", "", "NASA Science", NASA_DE,
     ["Scientists previously thought that the universe's expansion would likely be slowed down by gravity over time"], "Line 2"),
    ("R05", "The distant supernovae were fainter than expected.", "over 50 supernovae", "Nobel Prize Outreach", PRESS,
     ["over 50 distant supernovae whose light was weaker than expected"], "Line 4"),
    ("R06", "They were therefore farther away than expected (High-z team paper, submitted May 1998).", "10% to 15% farther (against a low-density universe without a cosmological constant)", "Riess et al., arXiv astro-ph/9805201", "https://arxiv.org/abs/astro-ph/9805201",
     ["10% to 15% farther than expected"], "Line 5"),
    ("R07", "The Supernova Cosmology Project analysed 42 Type Ia supernovae.", "42 supernovae", "Perlmutter et al., arXiv astro-ph/9812133", "https://arxiv.org/abs/astro-ph/9812133",
     ["analysis of 42 Type Ia supernovae discovered by the Supernova Cosmology Project"], "Background"),
    ("R08", "Type Ia supernovae have a known luminosity, so their faintness measures distance.", "", "NASA Science", NASA_DE,
     ["which are known to have a certain level of luminosity"], "Background"),
    ("R09", "Hubble observations, with ground-based observatories, showed the expansion is accelerating.", "", "NASA Science (Hubble)", "https://science.nasa.gov/mission/hubble/science/science-highlights/discovering-a-runaway-universe/",
     ["the universe is not just expanding but accelerating"], "Lines 6-7"),
    ("R10", "Cosmic energy budget: about 5% ordinary matter, 27% dark matter, 68% dark energy.", "5 / 27 / 68 %", "NASA Science", "https://science.nasa.gov/dark-matter/",
     ["normal or visible matter (5%), dark matter (27%), and dark energy (68%)"], "Line 9"),
    ("R11", "Planck 2013 results: dark energy 68.3%, dark matter 26.8%, ordinary matter 4.9%.", "68.3 / 26.8 / 4.9 %", "ESA (Planck)", PLANCK,
     ["accounts for 68.3%", "26.8%", "4.9%"], "Line 9"),
    ("R12", "Planck 2018 final parameters: matter density 0.315 +/- 0.007, which in a flat universe leaves about 68.5% for dark energy (derived here).", "Omega_m = 0.315 +/- 0.007", "Planck Collaboration, arXiv 1807.06209", "https://arxiv.org/abs/1807.06209",
     ["0.315\\pm 0.007"], "Line 9 (cross-check)"),
    ("R13", "Current NASA and ESA pages give slightly different values, 68.3-70% and 69%; the script says 'roughly 68 percent'.", "68.3-70%; 69%", "NASA Science; ESA (Euclid)", NASA_DE,
     ["approximately 68.3 to 70% of the universe is dark energy"], "Line 9"),
    ("R14", "ESA's Euclid science page gives dark energy as 69% of the energy density.", "69%", "ESA (Euclid)", EUCLID,
     ["accounts for the vast majority (69%) of the energy density of the Universe"], "Cross-check"),
    ("R15", "Dark energy matters on very large scales, where it drives the expansion faster.", "", "NASA Science (Roman)", ROMAN_DE,
     ["Though weak on small scales, dark energy dominates across vast stretches of the cosmos"], "Lines 8, 14"),
    ("R16", "OPEN QUESTION: what dark energy is remains unknown.", "", "Nobel Prize Outreach", PRESS,
     ["what that dark energy is remains an enigma"], "Line 10"),
    ("R17", "OPEN QUESTION: current fundamental physics does not explain its existence or size.", "", "ESA (Euclid)", EUCLID,
     ["cannot be explained with our current knowledge of fundamental physics"], "Line 10"),
    ("R18", "CANDIDATE: Einstein's cosmological constant (an energy of empty space).", "", "Nobel Prize Outreach", POPULAR,
     ["cosmological constant"], "Line 11"),
    ("R19", "OPEN QUESTION: recent results hint that dark energy may change over time.", "", "NASA Science (Roman)", ROMAN_DE,
     ["Recent results hint that dark energy may be changing over time"], "Line 12"),
    ("R20", "CANDIDATE: general relativity may need revision on cosmological scales.", "", "ESA (Euclid)", EUCLID,
     ["our understanding of gravity, needs to be revised on cosmological scales"], "Line 13"),
    ("R21", "Webb observations confirmed that Hubble's expansion measurements were accurate (the expansion-rate puzzle remains).", "2023", "NASA Science (Webb)",
     "https://science.nasa.gov/missions/webb/nasas-webb-hubble-telescopes-affirm-universes-expansion-rate-puzzle-persists/",
     ["an initial Webb observation in 2023 confirmed that Hubble measurements of the expanding universe were accurate"], "Background"),
    ("R22", "NASA's Nancy Grace Roman Space Telescope, which will study dark energy, launched on 30 August 2026.", "30 Aug 2026", "NASA Science (Roman)", "https://science.nasa.gov/mission/roman-space-telescope/",
     ["Launch August 30, 2026"], "Background (not in script)"),
]


def plain(markup):
    t = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", markup)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return normal(t)


def normal(t):
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("\xa0", " ")
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"\s+([,.;:)])", r"\1", t)


def main():
    pages, results = {}, []
    for cid, claim, figure, org, url, quotes, used in CLAIMS:
        if url not in pages:
            r = requests.get(url, headers=UA, timeout=60)
            pages[url] = (r.status_code, plain(r.content.decode("utf-8", "replace")))
        status, text = pages[url]
        found = [normal(q).lower() in text.lower() for q in quotes]
        results.append({"id": cid, "claim": claim, "figure": figure, "organisation": org, "url": url, "quotes": quotes, "used": used,
                        "http_status": status, "verified": status == 200 and all(found)})
        print(cid, status, "verified" if results[-1]["verified"] else f"NOT VERIFIED {found}")
    today = dt.date.today().isoformat()
    ok = sum(r["verified"] for r in results)
    out = ["# Research sources: What is dark energy?", "",
           f"Accessed {today}. {ok} of {len(results)} entries verified: the page loaded and each quoted passage was found on it by an automated text match.", "",
           "## Established versus open", "",
           "| Established by observation | Still unknown |", "|---|---|",
           "| The expansion of the universe is accelerating (supernovae, 1998, and later evidence). | What dark energy physically is. |",
           "| In the standard cosmological model, dark energy is about 68% of the universe's energy content. This figure depends on that model; published values run from about 68% to 70%. | Whether it is a cosmological constant (vacuum energy), a field that changes, or a sign that general relativity needs revision. |", "",
           "## Verified claims", ""]
    for r in results:
        out += [f"### {r['id']}. {r['claim']}", "",
                f"- Figure: {r['figure'] or 'none'}", f"- Source: {r['organisation']}", f"- URL: {r['url']}",
                "- Passage: " + "; ".join(f'"{q}"' for q in r["quotes"]), f"- Used in: {r['used']}",
                f"- Check: {'verified' if r['verified'] else 'NOT VERIFIED'} (HTTP {r['http_status']})", ""]
    out += ["## Notes on conflicting or older figures", "",
            "- The 2011 Nobel material describes dark energy as more than 70% (popular information) or about three quarters (press release). Those are older estimates and are not used.",
            "- Planck results are quoted from ESA's 2013 release and the Planck Collaboration's 2018 paper.",
            "- Euclid is cited from ESA's science page; several guessed ESA overview addresses returned 'not found' and are not cited.",
            "- The script's 'two teams watched distant exploding stars' refers to the teams' observations. The on-screen supernova (SN 1994D, a nearby one) and other pictures are illustrations of the subject, not the 1998 survey data."]
    RESEARCH.mkdir(exist_ok=True)
    (RESEARCH / "research_sources.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    json.dump(results, open(RESEARCH / "research_verification.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{ok}/{len(results)} verified")


if __name__ == "__main__":
    main()
