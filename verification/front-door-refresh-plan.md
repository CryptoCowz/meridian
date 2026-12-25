# Front-door refresh — 25 December 2026

User supplied `/home/ubuntu/upload/pasted_content_2.txt` (new Gemini review). Scope: its three explicit fast fixes, not the unverified marketing claims.

Feedback claims Resource Command Center is the wrong front door and recommends `/resources/`; catalog repeated historical-record sentence; consolidate caveats; collapse old four-screen docs.

Findings: source catalog three historical descriptions repeated sentence5x (catalog append bug in refresh_guides.py). Current root is already interactive six-screen Command, with38matters,35nominal,3decisions,one truststrip. No evidence root is guidehub; cannot re-probe NS dueHTTP465.

In progress: build_resources OUT now dist/resources, manifest `/resources/`, `/guides/` legacy alias; catalog PDF/caption normalization supports both. Historical cards moved into closed `<details id=historicalArchive>`3cards. Audit truststrip shortened to `SIMULATION·SYNTHETICDATA·READ-ONLYCONCEPT`, removedkeyboardhint/repeatedsystemmini; linksresources. Hub returnbutton LiveCommanddemo.

Next: JSauto-openarchiveforsearch/filter; catalogdedupe; guide links resources; routes4 includinglegacyguides; NS.htaccessredirect guides/* resources/*; tests170ish; update requirements/architecture and guide/docs links. No inventedROI,48hpilot,14seconds,48hourmigrationor4hours/week. Existing9videosunchanged.

Prior NS guides uploadcomplete65files; receipt3fd0377/cbdbcee; publicaccessblockedourIP465. Latest guidance userfeedback fastfix scopeimplicit implementation. Don'tdeploywithoutnewrequest; likely userwillaskuploadafterbuild.

## Completion — 25 Dec 2026

Implemented: interactive six-screen demo at `/`, 31-guide library at `/resources/`, permanent `/guides/` compatibility redirects for media/readers/downloads, three independent collapsed historical archives, single `SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT` strip, and guide-reader trust strip. Historical-record sentence is deduplicated to exactly once per card. Browser regression additionally caught and fixed fragmented rail labels.

Final local results: audit 40/40; navigation 390/390; expansion 58/58; matter cards 33/33 desktop + 65/65 on each of four additional widths; resources 173/173. Static package CRC validated, 152 files; Network Solutions redirects match the local redirect host. No external runtime, live connector or legal-model call was added. Public-hosted verification remains unverified (Network Solutions HTTP 465 blocked the sandbox); the latest revised package is not yet uploaded.

## Public confirmation — 25 Dec 2026, 12:34 ET

Confirmed public HTTP 200 and byte-for-byte hashes for root demo, resource hub, pilot and deployment reader. Independent fetch confirms the latest hub copy and compact trust strip. Missing routes return 404. Real Chromium confirms /guides/ compatibility fallback lands at /resources/ with the latest archive. No HTTP 301 was observed, so permanent server-redirect support is not claimed. Canonical public video delivery checked. Network Solutions FTP credentials were deleted after the upload.

## Complete public upload verification — 25 Dec 2026, 12:40 ET

Cache-busted HTTPS GET and SHA-256 comparison completed for all 152 exported files. All 150 runtime assets match the local release, including demo, hub, guides, readers, videos, captions and downloads. Two ancillary artifacts differ: the legacy root styles.css served an older copy but is unreferenced by current pages; build_benchmark.py returns HTTP 500 from the host but is a maintainer-only source file not loaded publicly. Overall result is accurately 150/152, not 152/152. No current product functionality depends on the exceptions.
