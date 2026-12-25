# Meridian instructional-video production sources

This folder contains reproducible sources for the three real-UI lessons covering production gaps 2, 3 and 4. It is not a new deployment package.

## Reproduce

Serve the verified local prototype at `http://127.0.0.1:3000` from the static Meridian workspace. The capture entry is `/?render=1`; deterministic render mode ignores saved state and does not persist writes.

```sh
python3 -m pip install playwright pillow
python3 -m playwright install chromium   # or use /usr/bin/chromium
cd /path/to/unpacked/meridian-instructional-video-sources
python3 capture_states.py
python3 render_series.py
```

`capture_states.py` opens a fresh browser context for each lesson, operates native readiness buttons, asserts gate results and saves 22 actual UI frames plus `states.json`. Lesson 2 approves §7.3 through the actual document control before alignment. Lesson 3 completes version/consent prerequisites first; lesson 4 completes those and the supported-answer review. A visible prerequisite band explains these steps above the subtitles. Capturing remains local and synthetic.

`render_series.py` reuses the included `audio/v*.wav` narration, reads the returned word timestamps from the `_transcription_*.json` files, builds the caption cues, measures source durations and assembles the video frames. It writes final MP4s, SRT/WebVTT captions, mixed narration and timing/stream manifests to `rendered/`. This does not regenerate speech or use a live model.

`capture.css` only styles the capture overlay, prerequisite band and recording zoom. It is injected into browser frames, not added to application source. The existing UI screenshots are sufficient to rerun `render_series.py` without a browser. `capture_states.py` requires the static prototype and browser. `verify_series.py` performs full video/audio decode, stream/duration and caption checks and writes a full-frame QA contact sheet plus `media-verification.json`.

## Files

- `audio/`: fifteen narration passages, five per lesson, and the returned STT JSON/text evidence.
- `assets/`: actual UI frames at 1920 × 1080.
- `captions/raw/`: transcription console logs, preserved as production evidence.
- `rendered/`: finished videos, editable captions, narration WAVs, per-video manifests, `media-verification.json` and the final QA sheet.
- `storyboard.md`, `storyboard-contact-sheet.png`, `VIEWING_GUIDE.md`, `states.json`: viewing plan, instruction and actual-state evidence.
- `render_series.py`, `capture_states.py`, `verify_series.py`, `capture.css`: reproducible capture, assembly and verification.

## Production limits

The UI source commit is `e3f9a9e1d10136e1e5da745959a0be58524cc366`. All matter and cohort data are synthetic. No live legal-system connector, authenticated permission backend, external signature transmission, real legal model call or measured legal market benchmark is used. The videos document the local harness, not legal advice, legal correctness, signed execution evidence or readiness to close a real matter. The existing public deployment, saved routing and publishing configuration remain unchanged.
