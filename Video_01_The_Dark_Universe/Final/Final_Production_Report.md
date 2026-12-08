# Final Production Report — Video 01

**The Dark Universe: What Roman Will Search For** · RestoraScience · report date 28 November 2026

## 1. Status

The film and its publishing materials are complete and passed the automated checks below. Nothing has been uploaded, published or purchased.

Three things need your attention before publishing:

1. **Publish before 7 December 2026, or revise.** Roman's first images are scheduled for that day. From then on, the wording in Chapter 11, Chapter 12 and the description is out of date.
2. **No person has listened to or watched the film in real time.** It was checked with automated tools and sampled frames. Please play it through, or at least sample every chapter.
3. **Check the six joint-credit images** in section 6 if you want the most cautious rights position.

## 2. Deliverables

All paths are inside `Video_01_The_Dark_Universe/`.

| Item | Location |
|---|---|
| Film (3.26 GB) | `Final/RestoraScience_The_Dark_Universe_1080p.mp4` |
| Subtitles | `Final/RestoraScience_The_Dark_Universe.srt` and `.vtt` |
| Title, description, timestamps, tags, playlist text, pinned comment | `Final/YouTube_Title_Description_Tags.md` |
| Thumbnail, 1280×720 | `Thumbnail/thumbnail.jpg` and `.png`, with credit |
| Script (12 chapters and complete) and pronunciation guide | `Script/` |
| Research notes, sources, fact-check report | `Research/` |
| Asset manifest, attribution, missing assets | `Assets/asset_manifest.csv`, `attribution_credits.md`, `missing_assets.csv` |
| Narration tracks | `Voiceover/` |
| Chapter edit files, mixed audio, rendered chapters, QA results | `Editing/` |

## 3. What the film is

| Property | Value |
|---|---|
| Running time | 2:03:47 (7,427.3 s) |
| Picture | 1920×1080, 30 fps, H.264 High, yuv420p, 222,819 frames |
| Sound | AAC, 48 kHz, stereo, English |
| Structure | 21-second opening, 12 chapters of 9.8 to 10.9 minutes with title cards and MP4 chapter markers, quiet closing card |
| Visuals | 505 shots, none reused: 397 archive images, 49 archive clips, 59 original animated diagrams (plus opening, title and closing cards) |
| Shot length | 14.4 s on average; shortest 5.3 s, longest 43 s |
| Narration | 14,563 words, synthetic voice (Kokoro-82M, blend of two voices), about 115 to 124 words per minute |
| Music | Original synthesised ambient score, no samples |

## 4. Quality checks

Run on the final MP4 and subtitle files. Raw results: `Editing/qa/qa_results.json`.

| Check | How | Result |
|---|---|---|
| At least 120 minutes | File probe | **Pass**: 123.8 minutes; video and audio the same length |
| Format | File probe | **Pass**: 1080p, 30 fps, H.264 and AAC |
| All chapters in order | Chapter markers and edit files | **Pass**: 1 to 12 |
| Decodes start to end | Every video frame and the audio decoded | **Pass**: no errors. Not played through by a person in a media player |
| Black screens | Automated detection | **Pass**: 12 detections, all at planned chapter fades |
| Frozen picture | Automated detection (2 s or longer) | **Pass with note**: none in video clips. 207 detections across 52 shots: diagrams holding after their animation ends, very slow moves on still images, and the closing card. Longest single detection 18 s |
| Repeated visuals | Asset IDs and automated similarity search | **Pass with note**: no asset used twice. The first run flagged 40 look-alike pairs and the real duplicates among them were replaced. The final run flags 35, all from that reviewed set: false matches or distinct pictures. Some objects appear in more than one release, for example a cluster with and without a mass overlay |
| Loudness | Measured on final audio | **Pass**: −16.9 LUFS integrated, range 3.5 LU, true peak −2.9 dBFS |
| Silences | Longer than 2 s, below −55 dB | **Pass**: none |
| Music level | Measured per chapter before final level trim | **Pass**: about 19 dB below the voice while it speaks |
| Narration complete and intelligible | Speech recognition on each chapter's narration track | **Pass with note**: 95.7% to 98.4% word match. Low-scoring sentences were rechecked alone; remaining differences were in how numbers, names and word breaks were transcribed. Not judged by ear |
| Subtitle files | Parsed | **Pass**: 1,552 cues in each; no overlaps, no cue past the end, at most two lines, longest line 45 characters. 7 cues exceed 21 characters per second |
| Subtitle timing | Independent speech recognition on 16 samples of final audio | **Pass**: 117 cue starts, median offset 0.08 s, 95th percentile 0.60 s |
| Picture and labels | Frames inspected by the AI producer | **Pass**: see below |

**Visual review.** All sample sheets from the first full assembly were inspected. Six chapters (1, 2, 5, 6, 10, 12) were then rebuilt. After that, the sheets covering those chapters, every changed shot at full-frame layout, and all 49 video clips at five points each were inspected again. Chapters 3, 4, 7, 8, 9 and 11 were not re-rendered.

**Abrupt cuts.** Shots are joined with cross-dissolves and chapters with fades by design. Smoothness was not judged by watching in real time.

### Fixed after the first check

An ESA logo screen at the start of one clip; a clip with its own burned-in text; a logo graphic; several near-identical pictures; a clip that stayed still too long and never reached its captioned subject; one image with ESA listed first in the credit. An outdated diagram count in the asset manifest was also corrected.

## 5. Where it differs from the brief, and known weaknesses

**Narration**
- The voice is synthetic. It is calm and consistent, but lacks the phrasing of a good human narrator.
- It runs longer and slightly faster than planned: 14,563 words against about 13,200 (numbers are written out), and 115 to 124 words per minute against about 110.
- "Einasto" is pronounced roughly "EYE-nah-sto". Check it by ear.

**Pictures**
- 506 distinct archive items and diagrams, above the 360 to 480 target (447 are archive items).
- Some shots run well past 20 s, mostly explanatory diagrams: the longest are 43 s (two diagrams), 33 s and 32 s.
- Two images are only loosely related to the narration: a black hole in a dwarf galaxy (Chapter 6, axion section) and a supermassive black hole simulation (Chapter 6, primordial black hole section).
- One clip's caption uses Roman's former name, WFIRST (Chapter 11).
- The lensed-supernova light-path graphic (0:47:50) is labelled "Artist's impression", although it is an explanatory graphic built from telescope images.
- One zoom clip (about 0:03:00) includes constellation drawings that are part of the source video.
- On-screen captions and credits are small. They will be hard to read on a phone, and fainter over bright pictures.

**Not obtained**
- ESA main-site imagery, including the Euclid Einstein ring around NGC 6505. The narration mentions it while other, correctly captioned rings are on screen.
- Photographs owned by the LZ, XENONnT, ADMX and DAMA experiments (labelled schematics are used), and most historical portraits.
- Four downloads failed (one restricted licence, three with no usable video file). See `Assets/missing_assets.csv`.
- NASA Scientific Visualization Studio media refused automated access, and Wikimedia Commons did not resolve on this network. Neither restriction was worked around.

**Research**
- 155 claims tracked: 122 supported by two or more retrieved sources, 33 by one, none unsupported. Some single-source details, mainly historical ones, rest on Wikipedia alone; see the fact-check report.
- Support was found by automated passage matching, with closer reading of nuanced and recent claims. **No scientist has reviewed the film.**

## 6. Rights

- ESA/Hubble, ESA/Webb, ESO and NOIRLab material (328 items) is used under CC BY 4.0. Keep the on-screen credits and the licence line in the description.
- NASA material (119 items) is used under NASA's media usage guidelines. It implies no endorsement. Some pictures show the NASA or mission logos, or recognisable people; the guidelines place extra limits on using these in advertising or promotion, so do not reuse those frames that way.
- These NASA-distributed releases also credit ESA or other partners. Confirm them if you are concerned, or ask for them to be replaced:

| Asset | Time | Credit |
|---|---|---|
| 433 | 0:27:53 | NASA/ESA/JPL-Caltech/Conroy et al. 2021 |
| 432 | 0:28:08 | NASA/JPL-Caltech/ESA/CXC/STScI |
| 484 | 0:36:15 | NASA/JPL-Caltech/ESA (includes a Planck map) |
| 142 | 0:43:58 | NASA, ESA, A. Nierenberg, T. Treu |
| 698 | 1:04:06 | NASA/ESA/Johns Hopkins University |
| 886 | 2:01:21 | NASA/ESA/STScI/G. Bacon |

- This was a good-faith licence review, not legal advice, and it cannot guarantee that no automated copyright claim will be raised.

## 7. Before you publish

1. Check the date. On or after 7 December 2026, ask for Chapters 11 and 12 and the description to be updated.
2. Watch and listen to the film.
3. In YouTube Studio, declare the synthetic narration honestly in the altered or synthetic content question.
4. Upload the SRT as English captions and use `Thumbnail/thumbnail.jpg`.
5. Link the full credit list (`Assets/attribution_credits.md`); it is too long for the description.
6. Check for newer Roman, DESI or Euclid results.
