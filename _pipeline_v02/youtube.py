"""Write the YouTube publishing materials with timestamps taken from the rendered chapter timeline."""
import json

from common import BASENAME, EDIT, FINAL, TITLE

DESC_LIMIT = 5000


def tc(sec):
    sec = int(sec)
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main():
    edls = [json.load(open(EDIT / "chapter_projects" / f"chapter_{n:02d}.json", encoding="utf-8")) for n in range(1, 13)]
    total = edls[-1]["offset_seconds"] + edls[-1]["frames"] / 30
    stamps = "\n".join(f"{tc(e['offset_seconds'])} {e['title']}" for e in edls)
    description = f"""A slow, calm journey across the Moon, from its bright highlands and dark lava seas to the valleys where twelve people once walked, around to the hidden far side and into the shadowed craters at the poles.

We follow how the Moon was born, how its craters, mountains and lava tubes formed, what the Apollo explorers found, what a lunar day and night are like, how the Moon shapes our tides and eclipses, and how people are returning, from Artemis II's flight around the Moon in April 2026 to the robotic landers of recent years.

Made for relaxed viewing and listening, including before sleep.

The rotating Moon and fly-over sequences are original visualisations made from NASA Lunar Reconnaissance Orbiter data (NASA SVS CGI Moon Kit). They are labelled on screen.

Facts are current to 1 December 2026. At that date NASA planned Artemis III as a 2027 test flight in Earth orbit, with the first crewed landing of the programme targeted for 2028.

CHAPTERS
{stamps}

KEY SOURCES
Moon facts: https://science.nasa.gov/moon/facts/
Lunar temperatures: https://science.nasa.gov/moon/weather-on-the-moon/
Moonquakes and the shrinking Moon: https://science.nasa.gov/moon/moonquakes/
Lunar Reconnaissance Orbiter: https://science.nasa.gov/mission/lro/
CGI Moon Kit (LRO colour and elevation data): https://svs.gsfc.nasa.gov/4720/
Artemis II: https://www.nasa.gov/mission/artemis-ii/
Artemis III and IV updates: https://www.nasa.gov/artemis-iii-news-and-updates/

IMAGE AND VIDEO CREDITS
Each image and clip is credited on screen. Sources: NASA, NASA Goddard, NASA Johnson, NASA Kennedy, NASA/JPL-Caltech, NASA Scientific Visualization Studio (NASA media usage guidelines); ESA/Hubble, ESO and NSF NOIRLab (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Material was cropped, panned, trimmed and captioned. No endorsement by any institution is implied.

Diagrams and music are original. Artist's impressions and simulations are labelled; diagrams are schematic. The narrator is a synthetic voice (Kokoro-82M).

#Moon #Apollo #Artemis"""
    if len(description) > DESC_LIMIT:
        raise SystemExit(f"description too long: {len(description)}")

    tags = ["the Moon", "Moon documentary", "lunar surface", "Apollo", "Apollo 11", "Artemis II", "far side of the Moon", "lunar south pole",
            "Lunar Reconnaissance Orbiter", "space documentary", "astronomy documentary", "science for sleep", "space documentary for sleep",
            "sleep documentary", "relaxing science", "moon craters", "lunar eclipse", "tides", "planetary science", "RestoraScience"]
    tag_line = ", ".join(tags)
    assert len(tag_line) <= 500, len(tag_line)

    pinned = ("Thank you for travelling across the Moon with us tonight. A question to think about: if you could stand in one place on the Moon "
              "for a whole lunar night, where would you choose, and what would you want to see?\n\n"
              "Note on dates: this film was researched up to 1 December 2026. Artemis plans change; if NASA or another agency has announced "
              "newer schedules or results, share the official link below and we will add a correction note where one is needed.")
    playlist = ("The Dark Universe and Beyond: calm, carefully sourced long-form astronomy documentaries from RestoraScience, "
                "explained slowly, with a clear line between what is established and what is still unknown.")
    keywords = ["how was the moon formed", "far side of the moon explained", "apollo landing sites today", "water ice on the moon",
                "how long is a day on the moon", "why do we always see the same side of the moon", "moon documentary for sleep",
                "artemis ii moon flyby", "lunar south pole", "long space documentary", "sleep documentary space"]
    md = f"""# YouTube Publishing Materials — Video 02

Nothing here has been uploaded or published.

## Before you publish (read this)
1. **Artemis plans can change.** The film describes plans as of 1 December 2026 (Artemis III as a 2027 Earth-orbit test; first crewed landing targeted for 2028). Check NASA's Artemis page before publishing.
2. **Disclose synthetic narration.** In YouTube Studio, answer the "altered or synthetic content" question honestly. The description already states that the voice is synthetic. The 3D Moon sequences are visualisations of real NASA data, not synthetic photographs, and they are labelled on screen.
3. Keep the on-screen credits and the licence line in the description (required by CC BY 4.0). The full per-asset list with links is in `../Assets/attribution_credits.md`.
4. Listen to the film once. The narration was checked by automated transcription, not by a human listener.

## Title
{TITLE}

Alternative (if you want a longer, searchable form): {TITLE} | Moon Documentary for Sleep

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
