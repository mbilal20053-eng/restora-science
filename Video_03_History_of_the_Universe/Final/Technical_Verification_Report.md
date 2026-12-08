# Technical Verification Report: *The Entire History of the Universe While You Sleep*

RestoraScience · Video 03 · report written 6 December 2026

Nothing has been uploaded, published or purchased. Every result in this report comes from a check that was actually run. Where something was not checked, the report says so.

## 1. Deliverables

| Item | File |
|---|---|
| Final film | `Final/RestoraScience_History_of_the_Universe_1080p.mp4` |
| Subtitles | `Final/RestoraScience_History_of_the_Universe.srt` and `.vtt` |
| YouTube title, description, tags, chapter timestamps, pinned comment | `Final/YouTube_Title_Description_Tags.md` |
| Thumbnail (1280×720) and credit | `Thumbnail/thumbnail.jpg`, `thumbnail.png`, `thumbnail_credit.txt` |
| Complete narration script (24 chapters, 18,381 words) | `Script/complete_script.md`, `Script/chapter_01.md` … `chapter_24.md` |
| Research, sources and fact-check | `Research/` (outline, claims, fact-check report, sources, verification notes) |
| Per-asset licence manifest and on-screen credit list | `Assets/asset_manifest.csv`, `Assets/attribution_credits.md` |
| Automated QA results and contact sheets | `Editing/qa/qa_results.json`, `Editing/qa/inspect_*.jpg` |

## 2. Specification and the honest gap

| Requirement | Delivered |
|---|---|
| 16:9, 1920×1080, 30 fps | Yes: H.264 High, yuv420p, 30/1 fps, AAC 48 kHz stereo |
| 24 chronological chapters | Yes, 24 chapters with embedded chapter markers, Big Bang to the far future |
| Target runtime 4 hours | **No. Runtime is 3 h 03 min 41 s.** The 24 fact-checked scripts, narrated slowly with calm pauses, come to about 3 hours. Reaching 4 hours would need about 6,000 more words or long silent interludes. You chose to keep the 3-hour version. |
| Calm synthetic narration | Yes: Kokoro-82M (Apache 2.0), the same voice blend as the Moon film. It is a synthetic voice and is disclosed. |
| Subtle music | Yes: original procedurally generated ambient score, no samples |
| Deadline of 6–7 hours | Not met in wall-clock time. The production itself took about 6–7 hours of machine time. The finish was delayed by two laptop sleep periods, a battery shutdown (20:36–23:58) and a picture-quality correction pass (Section 5). |

## 3. Narration and subtitles

- **Narration:** 24 chapters, 183.7 minutes, about 100 words per minute.
- **Transcript check:** the narration was transcribed automatically (faster-whisper) and compared with the script. Match per chapter ranged from **91.7% to 99.0%**.
  - 31 of 1,116 sentences scored below 80%.
  - The lowest-scoring sentences in chapters 4, 14, 18 and 22 were re-transcribed with a larger model, and each was spoken correctly. The low scores came from transcription errors, such as "Vera C." heard as "Vera Sea", or skipped segments.
  - No word-for-word human listening pass was done. Please listen once before publishing.
- **Subtitles:** 1,962 captions, with 0 overlaps, 0 empty or negative-length captions, and none more than two lines. The longest line is 45 characters, and the median reading speed is 11.7 characters per second.
  - An independent timing check covered 101 caption start times in 16 windows across the film. Median offset from the spoken word was **0.13 s**, and 95% were within 0.83 s.

## 4. Automated QA on the first assembly (16:20, 5 December), before the picture correction

| Check | Result |
|---|---|
| Full decode of every frame (330,622 frames) | 0 errors |
| Black frames | 24, all at planned chapter-card fades; none elsewhere |
| Audio loudness | −17.0 LUFS integrated, loudness range 5.6 LU, true peak −2.8 dBTP |
| Silences over 2 s | None |
| Image reuse | 764 image shots, 764 different files, no asset shown twice |
| "Frozen" frame flags | 146 short segments (342 s in total) across 25 shots. These are images held with very slow motion, the longest a 53 s hold in chapter 12. They are not encoder faults. |
| Near-duplicate pictures | 76 pairs flagged. Most are dark star fields that look alike. About 15 pairs are the same observation from two archives, such as the NASA and ESA copies of one Hubble image, shown in the same chapter. |

The full QA was run again on the corrected film. Section 9 has those results.

## 5. Picture-quality correction (after first QA)

The QA contact sheets showed that the automatic keyword-based picture selection had let some off-topic photos through:
- Four photos of people at a NASA panel event, about 3:20 into Chapter 1.
- Shuttle-era hardware and test photos, Skylab, museum displays, a "STEM day" photo and a Mars crater.

I replaced **31 shots in chapters 1, 4, 7, 9, 11, 12, 16, 17, 18, 21 and 24** with unused observatory images on the same topic: deep fields, nebulae, galaxies and supernova remnants from ESA/Hubble, ESA/Webb, ESO and NASA. All were already downloaded with licences recorded. Those 11 chapters were then re-rendered.

The narration, timing and length are unchanged, and I verified identical frame counts for each chapter. The earlier renders are kept in `Editing/chapter_projects/_before_fix/`, and the original picks in `_pipeline_v03/picks_before_fix.json`.

**Remaining limitation:** pictures were chosen automatically from titles and descriptions, not by a human. Some shots are only loosely matched to the sentence being spoken, for example planetary images in the Solar System chapters standing in for general scenes. No image is presented as something it is not; each carries its real title and credit on screen.

## 6. Images, licences and labelling

- **Archive assets:** 765 in all.
  - 441 under CC BY 4.0: ESA/Hubble (138), ESO (164), ESA/Webb (73) and NSF NOIRLab (66).
  - 324 from the NASA Image and Video Library, under NASA media usage guidelines.
- **Credits:** every image carries its title and credit on screen. The full list, with source page links and timestamps, is in `Assets/attribution_credits.md`.
- **Excluded material:** no photos credited to SpaceX or other third parties, no news footage, no stock libraries, and nothing behind a paywall or login.
- **Labels:** 68 shots are labelled **Artist's impression**, 3 **Computer simulation** and 2 **Animation**. No illustration is presented as a photograph.
- **Early universe:** very early-universe chapters (inflation, the first three minutes, the Dark Ages) have no direct photographs by nature. Those chapters use real deep-field and microwave-background observations together with labelled illustrations.
- **Original material:** the title card, chapter cards, music and thumbnail typography are original. The thumbnail background is the real Webb "Portion of the Hubble eXtreme Deep Field" (CC BY 4.0, credit in `thumbnail_credit.txt`).

## 7. Scientific accuracy

- **Claims and sources:** 47 key claims were logged. 16 are supported by two or more retrieved sources and 28 by one source. 3 had no page retrieved; they are established textbook facts but are marked as such. In total, 58 supporting URLs were retrieved from NASA, ESA, arXiv and observatory pages.
- **Specific checks confirmed** (`Research/verification_notes.md`):
  - Planck 2018: H₀ = 67.4 ± 0.5 and n_s = 0.965 ± 0.004.
  - The microwave background released about 380,000 years after the Big Bang.
  - The 5% / 27% / 68% composition of the universe.
  - Webb's first images in July 2022.
  - JADES-GS-z14-0 with oxygen detected; the script says "redshift about fourteen", and the ALMA value is 14.18.
  - The first gravitational-wave detection, GW150914, on 14 September 2015.
  - DESI DR2 evolving-dark-energy evidence at 2.8–4.2σ.
  - Rubin LSST began on 30 June 2026.
  - Roman launched on 30 August 2026 on a Falcon Heavy.
- **Corrections made to the script during fact-checking:**
  - Euclid: the first part of its first data release came in 2026.
  - Fast radio bursts account for "much of" the missing ordinary matter.
  - The most iron-poor star has less than one ten-millionth of the Sun's iron.
  - Hawking evaporation takes about 10⁸⁵ years for a billion-solar-mass black hole, and about 10¹⁰⁰ years for the largest.
- **Not independently re-fetched:** the Event Horizon Telescope image dates (M87* in April 2019, Sgr A* in 2022) and the GW170817 heavy-element result. Their source pages were blocked when fetched. They are widely documented but are marked unverified in the log.
- **Speculation is labelled as such:** the script separates established results from open questions and labels speculation, such as cyclic cosmologies, the far-future timescales and the information paradox.

## 8. Known limitations

1. The runtime is 3 h 04 min, not the 4 h originally requested.
2. Pictures were selected automatically and only spot-checked through contact sheets, not reviewed shot by shot. Twelve shots hold a single image for more than 30 s, the longest 53 s.
3. About 15 near-identical image pairs remain: the same observation from two archives, shown within the same chapter.
4. The narration is a single synthetic voice, and it has had no human listening review.
5. 28 claims rest on one retrieved source each, and 3 on none (textbook facts).
6. Facts are current to early December 2026. Cosmology results, especially on the Hubble tension and DESI dark energy, may change.
7. On YouTube, answer the "altered or synthetic content" question honestly. The description already discloses the synthetic voice.

## 9. QA on the corrected final film

The corrected film was assembled at 00:57 on 6 December, and `qa.py` ran in full on it, finishing at 01:39 with exit code 0.

| Check | Result |
|---|---|
| Container | MP4, 5.04 GB, duration 11,020.7 s (**3 h 03 min 41 s**), H.264 High 1920×1080 at 30/1 fps, yuv420p, AAC 48 kHz stereo; 24 chapter markers present and correctly titled |
| Full decode | 330,622 frames decoded, 0 errors |
| Black frames | 24, all at planned chapter-card fades; 0 elsewhere |
| Audio | −17.0 LUFS integrated, loudness range 5.6 LU, true peak −2.8 dBTP; no silences over 2 s |
| Subtitles (SRT and VTT) | 1,962 captions in each, 0 overlaps, 0 empty or negative-length, 0 past the end of the film, 0 over two lines; 1 caption above 21 characters per second |
| Subtitle timing against the final audio | 101 caption starts checked; median offset 0.13 s, 95% within 0.83 s |
| Image reuse | 764 image shots, 764 different files, no asset repeated |
| Slow-hold "frozen" flags | 149 short segments (348 s in total) across 26 slow-moving shots; not encoder faults |
| Near-duplicate pictures | 85 pairs flagged; 18 with correlation of 0.99 or more, which is the same observation from two archives |
| Off-topic photo scan | Titles of all shots re-scanned for events, people, hardware and test photos. What remains is relevant in context: Event Horizon Telescope observatory montages, an Earth view from Skylab in the young-Earth chapter, the Bennu sample and a scientist examining it in the origin-of-life chapter, and Europa Clipper being built in the present-day chapter. |
| Spot check | Frames at 3:21–4:00 of the final file confirmed that the panel-event photos were replaced by Hubble Deep Field and ESO MUSE observations, with credits. |

Thirty-three contact sheets from the final file are in `Editing/qa/inspect_*.jpg` for a quick visual review.

**Verdict:** the film passes every automated technical check. The open items are the editorial limitations in Section 8, mainly the 3-hour runtime and the automatically chosen pictures. A human viewing and listening pass is still recommended before publishing.
