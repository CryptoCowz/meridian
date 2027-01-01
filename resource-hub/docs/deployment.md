# Meridian web deployment

<!-- guide-refresh-2026-12-27 -->

> **Current deployment guide — reviewed 27 December 2026.** This is the practical build and static-hosting guide for the synthetic six-screen prototype. Source lives at https://github.com/CryptoCowz/meridian. Current public routes are `/`, `/resources/` and `/pilot.html`, under https://semajhtims.com/meridian/. Do not deploy without the owner's explicit approval. Meridian is proprietary and source-available under the root LICENSE; all rights are reserved, with limited personal non-commercial evaluation permission. See the licensing section below.

## Current product and source — 27 December 2026

SPA **v12 is the current agreement body**; **v13 is a staged amendment**, never operative before human approval. The synthetic document has 42 pages, with displayed numbered excerpts ending at page 12. The scenario snapshot is Wednesday 9 December 2026 at 09:42:18 ET. Its closing/access window is dated in the demonstration; those dates do not imply a production approval or legal advice.

The six screens are **Today, Active Draft, Approvals, Client Room, Precedents and AI Policy**. Today is partner-first. Active Draft makes the agreement the workspace. Approvals is human review and sign-off. Client Room removes internal notes. Precedents presents attributed public-case research. AI Policy explains synthetic firm policy and local adapter boundaries.

All client matters, agreement text, source excerpts, permissions, signatures, messages and cost cohorts are fictional or synthetic. There are no live iManage, Outlook, Teams, Billing, SPM or Client Room connections, real legal-model calls or production permission services. A four-week read-only pilot is proposed, not completed migration work.

## Build from reviewed source

Use Python 3 and Git. The application, preview and builders use the standard library and the repository's vendored Markdown renderer; no Node.js or host-side build service is required.

```bash
git clone https://github.com/CryptoCowz/meridian.git
cd meridian
python3 build_resources.py
python3 build_static.py
```

`build_resources.py` renders the resource readers and manifest from `resource-hub/`. `build_static.py` also performs that step, replaces `dist/`, and validates the ZIP at `meridian-prototype.zip`. The current export contains 246 browser files. `dist/`, the ZIP and Python caches are generated and excluded from Git.

To review the export locally:

```bash
python3 serve_export.py
# Open http://127.0.0.1:3003/
```

This preview adds the same `/guides/` → `/resources/` compatibility redirects used by the Network Solutions `.htaccess` template. A plain Python static server does not. See the [GitHub README](https://github.com/CryptoCowz/meridian#run-the-acceptance-suites) for all browser suites and their ports.

Public CSS, script and image references carry content-hash `?v=` tags so a browser does not keep a stale cached copy after an upload. `build_resources.py` writes those tags on the hub and guide readers. `python3 cache_bust.py` refreshes the committed HTML sources.

After publication, run the read-only scan:

```bash
python3 ux_scan.py
python3 ux_scan.py --base-url http://127.0.0.1:3003/
```

It writes a Markdown report, JSON results and homepage screenshots under `verification/ux-scan/`. The scan does not upload files or change hosting configuration.

## Upload the browser archive

Extract `meridian-prototype.zip` into the target public website folder. All exported files retain their relative paths, including `index.html`, scripts, styles, fonts, `resources/`, captions and downloadable media. No Python installation or build step is needed on the hosting server.

For the existing Network Solutions site, the target is `/semajhtims.com/meridian/`. Apply `ns-public/.htaccess` to that folder separately; it is deployment configuration and is not bundled into the browser ZIP. It supplies missing-route 404s, MP4 delivery and legacy-guide compatibility.

Do not use a partial reader-only upload. Verify the complete release against `verification/network-solutions-public-release-verification.json` and the cache-busted checker in `verify_public_release.py`. Temporary FTP credentials belong outside the repository and must be removed after use.

## Static-host requirements

- Missing routes and missing assets return HTTP 404, not the application HTML.
- Disable SPA fallback; this is a multi-page static site, not an unknown-route catch-all.
- Serve HTML, CSS, JavaScript, JSON, PNG, WOFF2, MP4 and captions with their correct MIME types.
- MP4 responses support byte-range requests and HTTP 206 for range playback.
- `/guides/` and its descendants reach `/resources/` through the configured redirect. Network Solutions currently uses a JavaScript compatibility fallback, not an HTTP 301.
- Do not expose maintainer scripts or credentials. `build_benchmark.py` is a source utility, not a required public endpoint.

## One authoritative public origin

The selected public origin is **https://semajhtims.com/meridian/**. The application's canonical URL, Open Graph and Twitter metadata use this origin through `public_metadata.py`. Guide readers use their own `/resources/` URLs. The 1200 × 630 social-preview image is served from the same origin.

The separate Manus deployment is not the canonical target of this public release. Historical Manus configuration and packaging records remain in the repository for provenance. Do not copy their stored route settings or publish two competing canonical origins for the same product. Changing the selected domain requires coordinated changes to the shared metadata module and publishing record before upload.

## Confirm the release

1. `/`, `/resources/` and `/pilot.html` return 200 with the expected content and matching canonical metadata.
2. The resource hub has 33 guides, fifteen videos, six visuals and four download packages. Historical guides remain collapsed.
3. A canonical lesson responds with `video/mp4`, supports HTTP ranges and plays with its captions.
4. Missing routes return 404. Legacy `/guides/` links land at `/resources/`.
5. Download every exported file with cache-busting GET and compare SHA-256 hashes, rather than relying only on upload receipts.

The December 25 public check recorded **150/152** matching files overall, with all 150 runtime files matching. Two ancillary exceptions were the unreferenced root `styles.css` and maintainer-only `build_benchmark.py`. These are historical release evidence, not a promise that the current host is unchanged. Recheck after every upload.

## Local acceptance — 27 December 2026

The current local sequence passed: final 186/186; navigation 390/390; expansion 58/58; audit 40/40; resource hub 179/179; and matter cards 33 desktop checks plus 65 checks at each additional width. The private synthetic harness retains its separate frozen acceptance record. Safari and screen-reader behavior remain unvalidated.

Build and regression evidence is recorded under `verification/`. Local checks do not replace hosted route, MIME, cache or download-byte verification. The application remains synthetic and self-contained; publication does not turn it into a production legal service.

## Application storage and privacy

The demonstration uses `meridian.matter.v1` and `meridian.production.v1` in local browser storage. A local draft review can write `meridian-demo-review` to this tab's session storage; that entry is unsigned, undelivered and not durable evidence. `?render=1` ignores saved state and suppresses writes. Reset demo restores baseline state; Clear local data requires two clicks and removes the demonstration storage keys.

Do not enter client documents, real credentials or sensitive information. Hosting analytics is separate from the local application and requires a consent/privacy decision before further external promotion.

## Repository and licensing

Use [GitHub](https://github.com/CryptoCowz/meridian) for the current source, contributor setup and issues. Meridian is proprietary and source-available under the root LICENSE: all rights are reserved, with limited personal non-commercial evaluation permission for the unmodified synthetic demo. Commercial use, hosting, deployment, modification and redistribution require prior written permission. This is not an open-source license. Third-party notices remain separate.
