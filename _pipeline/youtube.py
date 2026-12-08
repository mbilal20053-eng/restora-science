"""Write the YouTube publishing materials with timestamps taken from the rendered chapter timeline."""
import json

from common import EDIT, FINAL, TITLE

DESC_LIMIT = 5000


def tc(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main():
    edls = [json.load(open(EDIT / "chapter_projects" / f"chapter_{n:02d}.json", encoding="utf-8")) for n in range(1, 13)]
    total = edls[-1]["offset_seconds"] + edls[-1]["frames"] / 30
    stamps = "\n".join(f"{tc(e['offset_seconds'])} {e['title']}" for e in edls)
    description = f"""Most of the universe appears to be made of things we cannot see. This calm, long-form documentary follows the evidence for dark matter and dark energy, from Henrietta Leavitt's variable stars and Vera Rubin's spinning galaxies to gravitational lensing, exploding stars and the cosmic web, and then to NASA's Nancy Grace Roman Space Telescope: what it will search for, and what it cannot promise.

Made for relaxed viewing and listening, including before sleep.

Facts are current to 28 November 2026. Roman launched on 30 August 2026; its first images were then scheduled for 7 December 2026 and science operations expected by early 2027.

CHAPTERS
{stamps}

KEY SOURCES
Roman: https://science.nasa.gov/mission/roman-space-telescope/
Roman first-images advisory: https://www.nasa.gov/news-release/nasa-invites-media-public-to-view-roman-telescopes-first-images/
Wide-area survey: https://science.nasa.gov/mission/roman-space-telescope/high-latitude-wide-area-survey/
Composition of the universe: https://science.nasa.gov/dark-energy/
2011 Nobel Prize: https://www.nobelprize.org/prizes/physics/2011/press-release/
Supernova results (1998): https://arxiv.org/abs/astro-ph/9805201
Bullet Cluster (2006): https://arxiv.org/abs/astro-ph/0608407
DESI DR2: https://arxiv.org/abs/2503.14738
DES supernova recalibration: https://arxiv.org/abs/2511.07517
OGLE black-hole limits: https://arxiv.org/abs/2403.02386
MicroBooNE: https://news.fnal.gov/2025/12/microboone-finds-no-evidence-for-a-sterile-neutrino/
Rubin survey start: https://rubinobservatory.org/news/action-rubin-lsst-begins

IMAGE AND VIDEO CREDITS
Each image and clip is credited on screen. Sources: NASA, NASA Goddard, NASA/JPL-Caltech, NASA Kennedy (NASA media usage guidelines); ESA/Hubble, ESA/Webb, ESO and NSF NOIRLab (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Material was cropped, panned, trimmed and captioned. No endorsement by any institution is implied.

Diagrams and music are original. Illustrations, simulations and artist's impressions are labelled; diagrams are schematic. The narrator is a synthetic voice (Kokoro-82M).

#DarkMatter #DarkEnergy #RomanSpaceTelescope"""
    if len(description) > DESC_LIMIT:
        raise SystemExit(f"description too long: {len(description)}")

    tags = ["dark universe", "dark matter", "dark energy", "Roman Space Telescope", "Nancy Grace Roman Space Telescope", "space documentary",
            "astronomy documentary", "cosmology", "science for sleep", "space documentary for sleep", "gravitational lensing", "expanding universe",
            "Vera Rubin", "Type Ia supernova", "accelerating universe", "cosmic web", "James Webb", "Hubble", "relaxing science", "RestoraScience"]
    tag_line = ", ".join(tags)
    assert len(tag_line) <= 500, len(tag_line)

    pinned = ("Thank you for spending this time under the dark sky. A question to think about: which would you find more surprising, "
              "that dark energy turns out to be a perfectly constant property of space, or that it has been changing all along, and why?\n\n"
              "Note on dates: this film was researched up to 28 November 2026. If Roman, DESI or Euclid have announced newer results since then, "
              "share the official link below and we will add a correction note where one is needed.")
    playlist = ("The Dark Universe and Beyond: calm, carefully sourced long-form astronomy documentaries from RestoraScience. Dark matter, dark energy, "
                "space telescopes and the large-scale cosmos, explained slowly, with a clear line between what is established and what is still unknown.")
    keywords = ["what is dark matter", "what is dark energy", "Roman telescope mission explained", "evidence for dark matter", "why is the universe expanding faster",
                "galaxy rotation curves", "weak lensing", "supernova distance measurement", "DESI evolving dark energy", "long space documentary", "sleep documentary space"]
    md = f"""# YouTube Publishing Materials — Video 01

Nothing here has been uploaded or published.

## Before you publish (read this)
1. **Roman first images are scheduled for 7 December 2026.** If you publish on or after that date, the wording in Chapter 11, Chapter 12 and the description is out of date. See `Final_Production_Report.md`.
2. **Disclose synthetic narration.** In YouTube Studio, answer the "altered or synthetic content" question honestly. The description already states that the voice is synthetic.
3. Keep the on-screen credits and the licence line in the description (required by CC BY 4.0). The full per-asset list with links is in `../Assets/attribution_credits.md`; it is too long for the description, so consider posting it as a linked document.
4. Listen to the film once. The narration was checked by automated transcription, not by a human listener.

## Title
{TITLE}

Alternative (if you want a longer, searchable form): {TITLE} | Dark Matter & Dark Energy Documentary

## Description ({len(description)} of {DESC_LIMIT} characters)
```
{description}
```

## Chapter timestamps
```
{stamps}
```
Total running time: {tc(total)}

## Tags ({len(tag_line)} of 500 characters)
```
{tag_line}
```

## Search keywords
{', '.join(keywords)}

## Playlist description
{playlist}

## Pinned comment
{pinned}

## Suggested settings
- Category: Science & Technology
- Language: English; upload `RestoraScience_The_Dark_Universe.srt` as English captions
- Thumbnail: `../Thumbnail/thumbnail.jpg`
- Audience: not made for kids
- Mid-roll advertisements, if enabled: consider placing them only at chapter boundaries, or turning them off for a sleep audience
"""
    (FINAL / "YouTube_Title_Description_Tags.md").write_text(md, encoding="utf-8")
    print("youtube materials written; description", len(description), "chars; total", tc(total))


if __name__ == "__main__":
    main()
