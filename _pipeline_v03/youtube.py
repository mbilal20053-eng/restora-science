"""Write the YouTube publishing materials with timestamps taken from the rendered chapter timeline."""
import json

from common import BASENAME, EDIT, FINAL, TITLE, N

DESC_LIMIT = 5000


def tc(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main():
    edls = [json.load(open(EDIT / "chapter_projects" / f"chapter_{n:02d}.json", encoding="utf-8")) for n in range(1, N + 1)]
    total = edls[-1]["offset_seconds"] + edls[-1]["frames"] / 30
    stamps = "\n".join(f"{tc(e['offset_seconds'])} {e['title']}" for e in edls)
    description = f"""A slow, calm journey through the entire history of the universe: from the Big Bang and the first light, through the first stars and galaxies, to the birth of the Sun, Earth, life and humans, and onward to the far future and the long dark.

We follow the evidence one chapter at a time: cosmic expansion, inflation, the first three minutes, the microwave background, the Dark Ages, black holes, the cosmic web, how stars forge the elements, the formation of the Solar System, and what physicists think may happen next. Established science is kept separate from open questions and speculation.

Made for relaxed viewing and listening, including before sleep.

Facts are current to early December 2026. Pictures are real observations from NASA, ESA, ESO and NOIRLab where one exists; artist's impressions and simulations are labelled on screen, and diagrams are schematic. Pictures were selected automatically by topic and credited on screen.

CHAPTERS
{stamps}

KEY SOURCES (search these titles to find them)
Planck Collaboration, "Planck 2018 results. VI. Cosmological parameters" (Astronomy & Astrophysics, 2020)
NASA Science: "Universe Overview" and "Dark Matter" pages
NASA and ESA James Webb Space Telescope news releases
ESA/Hubble and ESA/Webb image releases
LIGO Scientific Collaboration: first detection of gravitational waves, GW150914 (Physical Review Letters, 2016)
DESI Collaboration: Data Release 2 baryon acoustic oscillation results (2025)
JADES Collaboration: spectroscopic confirmation of JADES-GS-z14-0 (2024)

IMAGE CREDITS
Every image is credited on screen with its title and source. Sources: NASA and NASA centres, used under NASA's media usage guidelines; ESA/Hubble, ESA/Webb, ESO and NSF NOIRLab, used under the Creative Commons Attribution 4.0 International licence (CC BY 4.0). Images were cropped, panned and captioned. No endorsement by any institution is implied.

Diagrams and music are original. The narrator is a synthetic voice (Kokoro-82M).

#Universe #BigBang #SpaceDocumentary"""
    if len(description) > DESC_LIMIT:
        raise SystemExit(f"description too long: {len(description)}")

    tags = ["history of the universe", "Big Bang", "universe documentary", "cosmology", "James Webb", "cosmic microwave background", "first stars",
            "black holes", "formation of Earth", "origin of life", "future of the universe", "space documentary", "astronomy documentary",
            "science for sleep", "space documentary for sleep", "sleep documentary", "relaxing science", "RestoraScience"]
    tag_line = ", ".join(tags)
    assert len(tag_line) <= 500, len(tag_line)

    pinned = ("Thank you for travelling through the whole history of the universe with us. A question to think about: which chapter surprised you most, "
              "and which open question would you most like to see answered?\n\n"
              "Note on dates: this film was researched up to early December 2026. Science moves on; if you know of newer results, share the official link and we will add a correction note where needed.")
    playlist = ("The Dark Universe and Beyond: calm, carefully sourced long-form astronomy documentaries from RestoraScience, "
                "explained slowly, with a clear line between what is established and what is still unknown.")
    keywords = ["history of the universe", "big bang explained", "how did the universe begin", "first stars and galaxies", "cosmic microwave background",
                "future of the universe", "universe documentary for sleep", "long space documentary", "sleep documentary space"]
    md = f"""# YouTube Publishing Materials — Video 03

Nothing here has been uploaded or published.

## Before you publish (read this)
1. **Check recent results.** Cosmology changes quickly (Hubble tension, DESI dark-energy results, Webb early galaxies). The film is current to early December 2026.
2. **Disclose synthetic narration.** In YouTube Studio, answer the "altered or synthetic content" question honestly. The description states that the voice is synthetic. No image is presented as a photograph unless it is a real observation; illustrations are labelled.
3. Keep the on-screen credits and the licence line in the description (required by CC BY 4.0). The full per-asset list with links is in `../Assets/attribution_credits.md`.
4. Listen to the film once. The narration was checked by automated transcription, not by a human listener.

## Title
{TITLE}

Alternative (if you want a longer, searchable form): {TITLE} | Documentary for Sleep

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
- Language: English; upload `{BASENAME}.srt` as English captions
- Thumbnail: `../Thumbnail/thumbnail.jpg`
- Audience: not made for kids
- Mid-roll advertisements, if enabled: consider placing them only at chapter boundaries, or turning them off for a sleep audience
"""
    (FINAL / "YouTube_Title_Description_Tags.md").write_text(md, encoding="utf-8")
    print("youtube materials written; description", len(description), "chars; total", tc(total))


if __name__ == "__main__":
    main()
