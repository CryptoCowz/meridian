# Meridian staging verification: 441 route checks and 186 browser checks passed

Meridian passed **441 of 441 route checks** and **186 of 186 browser checks on the isolated clean-checkpoint export**. The original workspace also passed 186 of 186 checks. These runs used an isolated strict-static staging environment; the public deployment remains on an earlier release, and the 404 routing fix has not been published.

Author: Manus AI  
Verification date: December 16, 2026

## Verified staging build

The staging build came from checkpoint `615304fa0bffab3be0ce18d478daf8e1edb79e83`, using `git archive HEAD` and the declared build command `python3 build_static.py`. The output contained 36 files. Every staged file matched the workspace export byte-for-byte.

The content-list SHA-256 was `80253c3842420234c2bab1cbb17bbc0aa0f5a3fa20c63cf5c03f261b12901ea0`. This digest covers the ordered SHA-256 values of the exported files; it is an export-identity check, not a signature or production-security certification.

A loopback-only Python static server served the separate staging directory. Its behavior was checked against the stored hosted policy `/*` → `static`, without `spaFallback`. The hosted matcher itself was not exercised.

## Route and asset results

Every exported file returned 200 for GET and HEAD, with empty HEAD bodies, matching Content-Length values and the exported bytes. Applicable HTML, CSS, JavaScript, JSON, image and font MIME types were checked. JSON and metadata files were not mistaken for HTML fallbacks.

The root and direct `index.html` served identical HTML bytes. Seven initial HTML dependencies and 18 CSS font references resolved successfully. Chromium loaded Inter, IBM Plex Mono and Source Serif 4. All four in-page surfaces remained available at the existing 1600-pixel frame width.

Nineteen unknown or non-export paths returned 404 for both GET and HEAD, including `/missing-page`, `/unknown/deep/path`, `/missing.css`, `/missing.js`, `/missing.json`, `/missing.png`, `/missing.ttf`, `/404`, `/404/`, `/meridian/`, `/health`, `/robots.txt` and `/sitemap.xml`. These missing responses did not contain the application document.

Googlebot, Bingbot, Twitterbot and Facebook user agents received the real entry document at the root and 404 for an unknown route. Root, repeated render-query, missing-query and HTTP-fragment requests were checked. The fragment is not transmitted in an HTTP request.

All 12 unsupported-method requests returned a non-success response. All six traversal requests failed to expose server source or any file outside the export. Two encoded traversal URLs normalized before transmission and served known export-owned files; those requests were accepted only with safe export bytes. Raw, unnormalized hosted-path behavior remains a separate hosted check.

The single-root-page manifest matched the source manifest and HTML title. Canonical and Open Graph URL values matched the confirmed public origin. The social image was a valid 1200 × 630 PNG. Absolute social-image tags remained intentionally unset until a public deployment includes the image.

## Browser workflow results

Both 186-check runs exercised Command, Matter Control, Flight Deck, Client Room and their shared state. They covered clause selection, linked materials and back navigation, Draft/Redline/Client-safe views, the economics indicator, local AI findings and human approval, consent and version conflicts, eight-page signature replacement, source-bound answers and abstention, and all four readiness controls.

The runs also covered economic uncertainty, cohort switching and review invalidation, persistence after reload, audit-tamper detection, reset, two-click local-data clearing, keyboard navigation and write-free render mode. Both runs reported no JavaScript errors.

The report’s browser checks use desktop Chromium 156.0.8078.114. Safari and mobile layouts were not tested.

## Evidence files

- [Machine-readable route results](verification/staging-route-results.json)
- [Workspace browser regression log](verification/workspace-regression-186.log)
- [Isolated staging browser regression log](verification/staging-regression-186.log)
- [Export identity and hash](verification/export-identity.json)
- [Read-only live deployment baseline](verification/live-baseline.json)
- [Repeatable route checker](verify_staging_routes.py)

The first route run failed seven assertions in the test script. Five were corrected index/JSON assumptions; two were safe URL-normalization cases. The corrected assertions were rerun against the same staging export. No application source was changed to obtain the passing route result.

## Checks that remain hosted

The live baseline still returned 200 for an unknown route and served the earlier HTML title. Its existing sitemap and robots documents were reachable; the new social image was absent. No publication was performed during this verification.

After an explicitly authorized publication, verify the hosted 404 status and empty platform error body, root and representative assets, generated sitemap/robots, canonical enrichment and cache behavior. The staging environment does not verify those platform behaviors. The existing prototype also remains a synthetic, local demonstration without a production legal-service backend.
