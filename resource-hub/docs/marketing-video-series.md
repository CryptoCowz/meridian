# Meridian — legal-community infographic video series

Meridian is presented here as an interactive **synthetic prototype** and a privately tested matter-workspace concept, not a certified production replacement for iManage. The sales invitation is a design-partner conversation about a safer, more useful legal-work experience. No live legal-system connection, real legal-model answer, customer testimonial, measured fee saving or verified iManage performance comparison is claimed.

## Watch the series

| Episode | Full duration | 45-second social cut | Story |
|---|---|---|---|
| 01 — The matter moves. Your workspace should. | 67.17s | 45.00s | The agreement as workspace; four views; version changes and consent decisions. |
| 02 — Trust before speed. | 92.13s | 45.00s | Source identity, abstention, role boundaries and four private testing gates; 135 local checks. |
| 03 — Beyond documents. Toward command. | 88.17s | 45.00s | Human approvals, reconciliation, governed production requirements, honest synthetic benchmarking and pilot invitation. |

All six masters are **MP4, H.264 High, 1080 × 1920, 30fps, AAC stereo at 48kHz**, with fast-start playback metadata. The narration is continuous and the soundtrack is instrumental. Native, high-contrast English captions are included in the videos. Separate SRT and WebVTT tracks are in `captions/`; `captions/social/` contains shorter tracks for the cut-downs.

| Master | Duration | Audio | File |
|---|---|---|---|
| Episode 01, full | 67.17s | Narration + music | `output/Meridian-Episode-01-Full.mp4` |
| Episode 02, full | 92.13s | Narration + music | `output/Meridian-Episode-02-Full.mp4` |
| Episode 03, full | 88.17s | Narration + music | `output/Meridian-Episode-03-Full.mp4` |
| Episode 01, social | 45.00s | Narration + music | `output/Meridian-Episode-01-Social-45s.mp4` |
| Episode 02, social | 45.00s | Narration + music | `output/Meridian-Episode-02-Social-45s.mp4` |
| Episode 03, social | 45.00s | Narration + music | `output/Meridian-Episode-03-Social-45s.mp4` |

## What the visuals mean

The dark cyan/orange motion-graphics system uses Meridian’s existing local Inter, Source Serif and IBM Plex Mono fonts. Scenes show actual product concepts and explicitly labeled local evidence, not fictional iManage functionality. The verified private-harness phone capture appears in the source-trust episode; the local-proof figures are 55/55 integration-stage checks, 11/11 standard-library tests and 69/69 Chromium/responsive checks, totaling 135/135.

The benchmark capsule shows a **synthetic NY cohort**, default n=24, median $455K and interval $401K–$497K. These figures are illustrative synthetic calibration, not real market fees, savings estimates or a fee guarantee. The historical comparison is a proposed decision aid, not a claim of live benchmark accuracy.

The private harness uses fixture identities, client-safe boundaries, source/version/checksum identities, OCR abstention, human approval expiry/single use, idempotency, lost-response reconciliation and a local checksummed audit chain. Its tests do not establish production security certification, an exact live iManage API compatibility claim or legal-system replacement readiness.

## Social cut-downs

The 45-second edits reuse the approved full-episode narration and picture, recut at sentence boundaries. No new model assets were generated for the social versions. Episode 02’s social story concentrates on the answer-quality problem, source evidence and local proof. Episode 03’s social story focuses on permission/version/human-approval questions, production discipline and the pilot invitation. The complete version retains the benchmark and source-trust material.

## Reproduce the motion graphics

The `source/` folder contains the deterministic Canvas2D renderer, scene data, local fonts, media checker and rendering scripts. FFmpeg 6.1.1, Node-compatible browser environment, Chromium and Python Playwright were used. Browser screenshots were encoded directly into the H.264 pipeline; the only authoritative production input is the reusable animation source, not stock footage.

```bash
# From the parent of the packaged source folder:
python3 -m http.server 9009 --bind 127.0.0.1
# In another terminal, with Playwright and FFmpeg available:
python3 source/capture_storyboard.py
python3 source/render_video.py
python3 source/verify_media.py
python3 source/edit_socials.py
```

The scripts expect `audio/`, `output/`, `captions/` and a scene-timeline JSON in the workspace. Those intermediate assets were used for the masters but are not included separately because the six MP4s already contain the complete final picture and audio. `storyboard.md` and `verification/` provide the visual shot plan and media receipts.

## Privacy and publishing

No existing Meridian prototype, public website, publishing route, connectors, Google Drive permissions or old instructional-video library were changed. No public upload or auto-publish occurred. The videos’ public access invitation remains **https://semajhtims.com/meridian/**; sandbox automated requests can encounter the hosting provider’s WAF. This package does not imply that the public site was deployed flawlessly or that the private harness is publicly reachable.

For a legal-community audience, the recommended message is: **“A different lens on legal work. Explore the synthetic Meridian preview, and let’s discuss a governed design-partner pilot.”**
