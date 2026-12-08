# Production report: What is dark energy?

Restora Science, YouTube Short, Day 1. Nothing has been uploaded or published.

## Result

27 of 27 automated checks passed on the exported files. The frame sheets and both thumbnails were also inspected visually by the AI producer. No person has watched or listened to the finished Short.

## Verification metrics

| Measure | Value |
|---|---|
| Duration | 55.000 s |
| Resolution | 1080x1920 |
| Frame rate | 30 fps constant, 1650 frames |
| Video | H.264 High, yuv420p, CRF 18, 4552 kb/s, fast start |
| Audio | AAC 48000 Hz, 2 channels, 189 kb/s measured (192 kb/s target) |
| File size | 32.7 MB |
| Loudness | -14.0 LUFS integrated, range 2.2 LU |
| True peak | -4.4 dBTP; 0 full-scale samples |
| Ambient drone | -29.0 dB relative to the voice |
| Narration | 100 words, 113.9 words a minute including pauses (136.5 while speaking); pauses 0.527-0.8 s |
| Voice | Kokoro-82M (Apache 2.0) stock voices am_onyx 55% + am_michael 45%, speed 0.81 |
| Shots | 15 distinct pictures, 3.03-3.97 s each |
| Captions | 26 cues of 3-5 words; 100/100 script words matched by speech recognition; text x 135-948, y 1191-1386 |

## All checks

| Check | Result | Detail |
|---|---|---|
| Resolution 1080x1920 | Pass | 1080x1920 |
| 30 fps constant | Pass | r=30/1 avg=30/1 frames=1650 |
| Duration 53-57 s | Pass | 55.000 s |
| H.264 High yuv420p | Pass | h264 High yuv420p |
| AAC 48 kHz stereo | Pass | aac 48000 Hz 2 ch 189 kb/s (encoder target 192) |
| Fast start (index before media) | Pass | moov atom precedes mdat |
| Full decode without errors | Pass | no errors |
| No unintended black frames | Pass | black intervals (intended fades only): [(0.0, 0.0666667), (54.866667, 54.966667)] |
| No frozen picture | Pass | freeze detections (>=0.5 s): [] |
| No audio dropouts | Pass | silences below -50 dB for >=1 s: [] |
| Loudness about -14 LUFS | Pass | -14.0 LUFS, LRA 2.2 LU |
| True peak <= -1.0 dBTP, no clipping | Pass | -4.4 dBTP, 0 full-scale samples |
| Caption words identical to clean script | Pass | 100 script words |
| 3-5 words per caption | Pass | 26 cues, 3-5 words |
| Cues ordered, no overlap | Pass |  |
| Script length 95-105 words | Pass | 100 words |
| Every caption renders | Pass | 26/26 |
| Side margins at least 100 px | Pass | text spans x=135..948 of 1080 |
| Captions within lower-middle zone (about 62-72%) | Pass | text spans y=1191..1386 = 62.0%..72.2% |
| 14-16 distinct images, none repeated | Pass | 15 shots |
| New visual every 3-4 s | Pass | shot lengths 3.03-3.97 s, mean 3.67 s |
| Media deliverables exist | Pass | 11 files |
| Thumbnail 1280x720 under 2 MB | Pass | (1280, 720), 1.13 MB |
| Shorts cover 1080x1920 | Pass | (1080, 1920), 2.02 MB |
| Narration about 110 words a minute | Pass | 113.9 wpm including pauses |
| Pauses 0.4-0.8 s | Pass | 0.527-0.8 s |
| Ambient bed 28-32 dB below voice | Pass | -29.0 dB (loudness difference) |

## Frame inspection

Sheets inspected: `08_final/qc/keyframes.jpg` (0, 3, 10, 20, 30, 40, 50, 54 s and the last frame), `caption_frames.jpg` (every caption), `crossfades.jpg` (every shot change), and both thumbnails.

- All 15 pictures sit on a dark background with a dominant object. Shots 1, 2 and 15 are crowded galaxy fields with one brightest subject. Full-size crops from shots 4, 6, 9, 11, 13 and 14 show no blocky enlargement; faint targets show the telescope's own grain (shots 11 and 14), and the lensed ring (shot 13) is slightly soft.
- Captions are large, spelled as in the script, inside the side margins and never clipped. Over the brighter pictures (shots 8 and 9) they stay readable thanks to the outline and shading, but the background is busier there.
- Frame 0.00 s and the last frame are black by design (fades).
- Mid-dissolve frames show two overlapping pictures with no flash or hard cut.
- Thumbnail and cover: one large galaxy, two words, readable in a 168-pixel-wide preview.
- Narrator median pitch measured at about 99 Hz (a low male register).

## Defects found and fixed

- First render: captions came out at about 56 px type size, below the 72-86 px specification. Raised to 78 px and re-rendered.
- Supernova 1994D sat under the caption area, and a few galaxies crowded it. Reframed; one picture rotated differently to move a bright star out of the way.
- Picture order adjusted so that each change follows its line of narration.
- One caption was too wide for the margins and was regrouped.
- A single-pass transcription of the whole voice track misheard two words. Checked sentence by sentence with two speech models, the audio matched the script; caption timing now uses the sentence-by-sentence method.

## Limitations

- The voice is synthetic (Kokoro-82M). Please listen once before publishing, especially around 0:26-0:30 and the last line, where the first whole-file transcription had differed.
- Pictures illustrate the narration; they are not the 1998 survey data. SN 1994D is a nearby supernova, Kepler's remnant is in our own galaxy, and the edge-on galaxy hosted a supernova in 1999.
- Telescope colours are processed representations (X-ray and infrared light shown as visible colours). Five pictures are rotated for the vertical frame, and all are colour graded.
- The 68% figure belongs to the standard cosmological model; published values range from about 68% to 70%.
- Facts were checked by matching quoted passages on primary-source pages. No scientist has reviewed the script.
- The Kepler picture's publisher record names only 'Chandra X-Ray Observatory'; the credit used here adds 'NASA /'. The other 14 credits match their publisher records exactly.
- The caption safe zone follows the percentages in the brief; YouTube's overlay differs between devices, so preview on a phone.
- The reference channel ScienceBeforeSleep was not viewed; the look follows the written brief, and nothing was copied.
- The build uses the Python environment and voice model in ../../../_pipeline, and the picture download step reads the Video 01 image catalogue.

## Deliverables

- `08_final/Restora_Science_Day01_What_Is_Dark_Energy.mp4`
- `07_thumbnail/thumbnail_1280x720.png`
- `07_thumbnail/shorts_cover_9x16.png`
- `02_script/narration_script.md`
- `02_script/narration_clean.txt`
- `05_captions/subtitles.srt`
- `05_captions/subtitles.ass`
- `01_research/research_sources.md`
- `03_assets/asset_licensing_log.md`
- `04_audio/voice_raw.wav`
- `04_audio/voice_master.wav`
- `04_audio/ambient_bed.wav`
- `04_audio/final_mix.wav`
- `06_project/build.py`

## YouTube publishing metadata

### Title

What Is Dark Energy? The Mystery Pushing the Universe Apart #Shorts

Shorter alternative: What Is Dark Energy? #Shorts

### Description (2306 of 5000 characters)

```
Most of the universe seems to be made of something we cannot see. In 1998, two teams studying distant exploding stars found that the expansion of space is speeding up. We call the cause dark energy, and nobody yet knows what it is.

In the standard model of cosmology, dark energy makes up roughly 68% of the universe's energy.

Sources: https://science.nasa.gov/dark-energy/
https://www.nobelprize.org/prizes/physics/2011/press-release/

Narration: synthetic voice. Music: original.

Image credits (cropped, rotated, colour graded and animated; no endorsement implied):
1. ESA/Webb, NASA & CSA, A. Martel (ESA/Webb, CC BY 4.0) https://esawebb.org/images/potm2301a/
2. NASA, ESA, CSA, V. Kokorev (University of Texas at Austin), A. Pagan (STScI) (ESA/Webb, CC BY 4.0) https://esawebb.org/images/weic2610c/
3. ESA/Hubble & NASA (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/potw1838a/
4. NASA / ESA, The Hubble Key Project Team and The High-Z Supernova Search Team (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/opo9919i/
5. NASA / Chandra X-Ray Observatory (NASA) https://images.nasa.gov/details/PIA06908
6. ESA/Hubble & NASA (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/potw1129a/
7. ESA/Hubble & NASA, D. Rosario Acknowledgement: L. Shatz (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/potw2121a/
8. ESA/Hubble & NASA, D. Thilker (ESA/Webb, CC BY 4.0) https://esawebb.org/images/potm2411b/
9. ESA/Hubble & NASA, M. Postman, P. Kelly (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/potw2527a/
10. NASA, ESA, and The Hubble Heritage Team ( STScI / AURA) (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/opo0501a/
11. NASA, ESA, and P. van Dokkum (Yale University) (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/heic1806a/
12. NASA/CXC/SAO/JPL-Caltech/STScI (NASA) https://images.nasa.gov/details/PIA13316
13. ESA/Hubble & NASA, S. Jha Acknowledgement: L. Shatz (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/potw2050a/
14. ESA/Hubble & NASA and N. Grogin (STScI) Acknowledgement: Judy Schmidt (ESA/Hubble, CC BY 4.0) https://esahubble.org/images/potw1545a/
15. NASA, ESA, CSA, and STScI (ESA/Webb, CC BY 4.0) https://esawebb.org/images/weic2209a/

CC BY 4.0: https://creativecommons.org/licenses/by/4.0/

#Shorts #DarkEnergy #Space #Astronomy #RestoraScience
```

### Tags

dark energy, what is dark energy, expanding universe, accelerating universe, dark matter, cosmology, astronomy, space, universe, Type Ia supernova, Nobel Prize physics 2011, Hubble, James Webb, NASA, ESA, space documentary, relaxing science, science before sleep, Restora Science, Shorts

### Hashtags

#Shorts #DarkEnergy #Space #Astronomy #RestoraScience

### Upload settings

- Declare the synthetic narration in YouTube Studio's altered or synthetic content question.
- Upload `05_captions/subtitles.srt` only if you want selectable captions; the captions are already burned into the picture, so showing both would duplicate them.
- Cover: `07_thumbnail/shorts_cover_9x16.png`. YouTube's options for custom Shorts thumbnails vary by account; if none is offered, pick a frame.
- Category: Science & Technology. Language: English. Not made for kids.
