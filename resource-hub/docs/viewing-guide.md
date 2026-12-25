# Meridian instructional video series

<!-- guide-refresh-2026-12-24 -->

> **Current implementation guide — reviewed 24 December 2026.** Original research/source dates remain labeled; this refresh updates the prototype response, not the external evidence base. All nine masters now play in the live resource hub's **Video library**, with separate MP4 downloads and existing VTT/SRT captions. The old standalone `instructional-videos/index.html` viewer is not part of the current release. Use each player's controls to play, pause, seek, change volume and enable captions; keep phone playback upright and expand Navigation only when exploring the prototype. The three instructional masters explain the original four-screen build, while the current prototype has six screens and the refinements in the navigation booklet. The legal-community episodes remain synthetic-preview marketing, not a live iManage comparison. No video was re-rendered for this refresh: do not assume its frames or narration depict the current six-screen layout, v12/v13 policy or current readiness state. Follow the updated written guides for current product behavior.

## Current viewing instructions — 24 December 2026

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

## Scope

These three lessons cover **production gaps 2, 3 and 4** from the build notes: **Version and consent**, **Validated source-bound answers**, and **Benchmark uncertainty**. The first production gap, Sources and access, is a prerequisite covered elsewhere. These are instructional walkthroughs of the working local prototype, not a legal-training course or a deployment certification.

The videos use actual Meridian UI captured from local checkpoint `e3f9a9e1d10136e1e5da745959a0be58524cc366`. All matter, signatures, source excerpts and cost-cohort records are synthetic. No live legal-system connectors, external signatures, authenticated production permissions or live legal model calls are used. No publication, route change or connector activation was made.

## Files

| Lesson | Duration | Video | Captions |
|---|---:|---|---|
| 02 — Version and consent | 86.23 s | [MP4](rendered/02-version-and-consent.mp4) | [SRT](rendered/02-version-and-consent.srt) · [VTT](rendered/02-version-and-consent.vtt) |
| 03 — Validated source-bound answers | 90.75 s | [MP4](rendered/03-validated-answers.mp4) | [SRT](rendered/03-validated-answers.srt) · [VTT](rendered/03-validated-answers.vtt) |
| 04 — Benchmark uncertainty | 95.83 s | [MP4](rendered/04-benchmark-uncertainty.mp4) | [SRT](rendered/04-benchmark-uncertainty.srt) · [VTT](rendered/04-benchmark-uncertainty.vtt) |

Each lesson is 1920 × 1080, H.264 video at 30 fps, with AAC narration at 48 kHz mono. English subtitles are burned in and supplied as editable SRT and WebVTT files. Charon provides the consistent instructional voice. There is no background music.

## Lesson 02 — Version and consent

0:00 — Scope and readiness tab.  
0:18 — Distinguish the board reference, agreement body and staged amendment.  
0:37 — Align consent and record approval separately.  
0:52 — Confirm the new signing set and upload eight fresh v13 pages.  
1:09 — Verify the local gate and distinguish demonstrations from execution evidence.

**Takeaway:** A correct agreement version does not by itself establish consent or a current signing set. Approval, alignment and signature-set restart are separate operations.

## Lesson 03 — Validated source-bound answers

0:00 — Scope and deterministic local evaluator.  
0:15 — Run the supported liability question and inspect citations.  
0:34 — Call a linked material and distinguish context from evidence.  
0:52 — Inspect incomplete-source, unknown-question and client-safe abstention examples.  
1:16 — Record source review and verify gap three locally.

**Takeaway:** A supported local answer with citations is not legal certification. Missing evidence and unauthorized client evidence must remain distinct from a generated legal answer.

## Lesson 04 — Benchmark uncertainty

0:00 — Scope and synthetic-cohort boundary.  
0:16 — Match closed matters and exclude open, outlier and outside-match records.  
0:33 — Inspect median confidence intervals and forecast-percentile uncertainty.  
1:01 — Audit exclusions, change cohort mode and invalidate the previous review.  
1:18 — Return to default, record review and verify gap four locally.

**Takeaway:** Percentile estimates need visible uncertainty and cohort disclosures. Changing inclusion rules invalidates a prior review; a synthetic calibration is not a guaranteed fee or measured legal-market benchmark.

## Using the lessons

Open the prototype at Matter Control → Readiness and follow along. Each lesson begins with a clean local profile. Lessons 03 and 04 assume the earlier local prerequisites are already complete. Lesson 04's guided $512K/$498K scenarios remain unchanged by cohort-mode analysis. Do not interpret GO chips as legal permission to close a real matter.

The prototype supports desktop Chromium. Mobile/Safari and live production capabilities remain outside this build. The existing public deployment is unchanged.

## Reusable production sources

The [production source package](meridian-instructional-video-sources.zip) contains the UI-capture script, recording CSS, real UI frames, narration, word-timing evidence, renderer, storyboards and manifests. Run the static application on `127.0.0.1:3000`, then execute `python3 capture_states.py` and `python3 render_series.py` from the unpacked production-source folder. Capturing requires Playwright and Chromium; rendering requires Python Pillow, FFmpeg and the included assets. Existing generated audio is reused rather than regenerated by the assembly script.

The renderer measures source-audio durations, aligns scene changes to actual spoken words, builds the narration mix and writes editable captions. It does not modify the product. `states.json` records real UI results for each hold; final per-video manifests record frame durations and media stream verification.
