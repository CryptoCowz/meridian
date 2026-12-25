# Meridian — Matter Control

An interactive launch-style matter-operations prototype with **Command → Matter Control → Flight Deck → Client Room → Evidence Library → AI Controls**. The agreement itself is the workspace, not a document image behind a dashboard.

Live prototype: https://semajhtims.com/meridian/  
Resource library: https://semajhtims.com/meridian/resources/  
Buyer and pilot brief: https://semajhtims.com/meridian/pilot.html

The GitHub source repository is private: https://github.com/CryptoCowz/meridian

```bash
git clone https://github.com/CryptoCowz/meridian.git
cd meridian
python3 build_resources.py
python3 build_static.py
```

Repository access follows the connected GitHub account's permissions. Grant collaborators access explicitly; visiting the public website does not grant access to this private repository.

Open Preview or run the local server. No database, model API, API key or live legal-service connection is required. The preview server uses Python's standard library; it serves static files and health/manifest endpoints only.

```bash
python3 server.py
# Port 3000 by default; override with PORT.
```

For a standalone offline copy, open `index.html` in desktop Chromium. The existing fonts and datasets are bundled. `?render=1` gives write-free deterministic captures while preserving document interactions.

## Try the workflow

Use the four step tabs, Next/Previous or keys 1–4. In Matter Control, select clauses and inline references, open related materials, try the outline search and switch Draft, Redline and Client-safe views. The upper-right economics capsule explains the forecast and scope drivers.

Every left-rail item is a native button, on all four screens. Shared `navigation.js` opens the relevant local view, material drawer, readiness tab or economics explanation. Buttons work with a pointer and Enter/Space; the selected destination has an active state and `aria-current`, and keyboard focus is visible. Escape dismisses the active overlay without leaving its screen.

1. Approve §7.3. Complete the Flight Deck review locally and record human approval. Upload the original eight signature pages.
2. Open **Readiness**. Run six local adapter checks and three access-boundary tests.
3. Align the board record to v13, record its local approval, confirm the signing-set restart and upload eight new pages.
4. Run a source-bound answer, review its citations and record source review. Unknown questions, missing dates, unsupported execution claims and client-only requests abstain.
5. Run benchmark uncertainty analysis; inspect matched/excluded cohorts and intervals, then acknowledge the limits. Switch modes to see the previous review invalidate.
6. Once all four local readiness checks pass, Command and Client Room can show GO. Reload restores the local demonstration.

**Reset demo** returns matter/control state to baseline and retains audit. **Clear local data** requires two clicks and removes both storage keys. Storage keys are `meridian.matter.v1` and `meridian.production.v1`; storage failure falls back to memory for the session.

## What is implemented

The source/access, version/consent, validated-answer and benchmark-uncertainty harnesses work locally. The project includes the original **186-check Playwright regression suite**, a dedicated `test_navigation.py` browser suite and a deterministic benchmark generator. The December 16 checkpoint passed 186/186 on both workspace and portable extraction. The current navigation suite passes 390/390 checks; the original 186 checks and evidence/AI acceptance 53/53 also pass. See `verification/` and `resource-hub-manifest.json`. Historical December 16/17 verification reports are superseded, not current publication evidence.

```bash
# Requires Playwright and Chromium.
MERIDIAN_HTML=/home/ubuntu/meridian/index.html python3 test-final.py
python3 test_navigation.py
# Start the preview first; the navigation suite uses /?render=1 on port 3000.
python3 build_benchmark.py
```

For strict-static staging checks, export to a separate directory and serve only that export on a loopback port:

```bash
python3 build_static.py
cp -a dist /tmp/meridian-staging-site
python3 -m http.server 3100 --bind 127.0.0.1 --directory /tmp/meridian-staging-site
# In another terminal:
python3 verify_staging_routes.py --base-url http://127.0.0.1:3100 \
  --export-dir /tmp/meridian-staging-site \
  --output /tmp/meridian-staging-verification/route-results.json
```

The route suite tests all exported files with GET/HEAD, body identity, MIME types, initial HTML/CSS dependencies, bundled font loading, missing-route 404s, crawler user agents, query handling, unsupported methods and traversal rejection. It uses Chromium and requires the application's existing Python dependencies. This isolated static server models strict 404 semantics; it does not verify the hosted platform's route matcher, generated sitemap/robots, published cache headers or HTML enrichment. Those checks require a published deployment. Local Python 404 pages are not asserted empty.

Benchmark calibration is synthetic: 32 records, default NY cohort n=24, median $455K, interval $401K–$497K, 3,000 deterministic bootstrap draws. The $512K and $498K scenarios are local guided scenarios, not live-model retraining or billing evidence. Full source/access controls remain the original measured synthetic cohort workflow, not a market-fee guarantee.

## Production boundary

All parties, agreement clauses, source excerpts, permissions, board/signature records, messages and cohorts are fictional or synthetic. Six adapter contracts, three policy tests, citation navigation, answer validation and checksummed audit demonstrate a local pattern. They do not establish live-provider authorization, authenticated identity, independent claim correctness, durable signed receipts or real execution evidence.

Production requires server-side permissions before retrieval, canonical source/revision/excerpt identity, explicit atomic claim validation, freshness-bound review invalidation, durable signed append-only audit and governed historical cohort data. No live iManage/Outlook/Teams/Billing/SPM/Client Room connection, real model call, external write or production backend is implemented by this prototype. The citation/access specification is a proposed contract, not an implemented backend.

Chromium acceptance covers six screens, 59 rail controls, 15 destinations and responsive layouts at 320–1440px, including overlays and the public resource hub. Safari and screen-reader behavior are not validated. See resource-hub-manifest.json and verification/ for the latest evidence.

## Public resource hub

Visit `https://semajhtims.com/meridian/resources/` for 31 guides with on-page readers, nine instructional video masters, six visual assets and three source/download packages. The hub provides native search and purpose filters, role-specific starting paths, captions and clearly explained demo/production boundaries. Three historical manuals and their dated records live in independent collapsed archives. `/guides/` remains a browser-compatible link for older readers; it is not an HTTP 301 server redirect on Network Solutions.

The hub source is curated in `resource-hub/`; `build_resources.py` renders the readers and export catalog. The latest local checks and hashes are in `resource-hub-manifest.json` and `verification/resource-hub-verification.json`.

## Project files

`requirements.md` records the approved product scope; `architecture.md` records serving, architecture and design. `index.html` is the port of the verified standalone `meridian-flow.html`. `navigation.js` maps the 15 distinct left-rail destinations to existing local views. `demo.js`, `document.js`, `production.js`, CSS, fonts, datasets and benchmark utilities retain the verified behavior.

`build_static.py` exports only the browser application and dependencies to `dist/`. `server.py` provides a dependency-free preview. `app.config.ts` sets committed project branding. `public/manus-routes.json` declares the single entry route.

## Deployable web archive

Build a browser-only ZIP from the saved HEAD checkpoint without changing the hosted site:

```bash
python3 build_static.py
```

The static export contains 152 browser files, including the six-screen demo, `/resources/`, readers, videos, captions and download packages. Git history, test scripts, evidence logs and local state are not in the web archive. The export script validates ZIP CRC and extracted bytes.

Use a static host with missing routes returning 404 and no SPA fallback. The Manus build exports `dist/` with `python3 build_static.py`; its routes are `/*` → `static`. The public semajhtims.com archive uses `.htaccess` rules for 404 responses, media MIME types and browser-compatible guide aliases. A different domain requires matching canonical and Open Graph URL updates. Reverify deployed responses after every upload.

The December 25 Network Solutions check downloaded all exported files with cache-busting HTTPS GET and compared SHA-256 hashes. All 150 runtime files matched byte-for-byte; overall result was 150/152. Two ancillary exceptions are documented: the unreferenced legacy root `styles.css` differs from the current export, and maintainer-only `build_benchmark.py` is blocked by the host. See `verification/network-solutions-public-release-verification.json` and `verification/front-door-refresh-plan.md`. These exceptions do not affect the current interactive demo or resource library.

## Publishing copy

`publishing-metadata.json` contains the product description, audience and boundary, title, short description, tagline, six keywords, social-preview copy and review results. The title is 35 characters, the description is 122 characters, and all six keywords meet the platform SEO panel's pass range. `social-preview.png` is a 1200 × 630 composition using the existing actual Command and Matter Control screenshots; it does not depict a newly implemented production service. The HTML includes descriptive title/description and Open Graph/Twitter text metadata.

The project has an existing public deployment at `https://meridian-zez4kldj.manus.space/`, serving the December 24 six-screen checkpoint after publication. The initial published HTML supplies matching canonical and `og:url` tags; the metadata record uses that confirmed permanent origin, not the local or embedded Preview address. The six-screen update was published December 24; public response checks follow the resource-hub release. Absolute social-image URLs remain pending until the image is publicly reachable and matching `og:image`/`twitter:image` tags can be verified. Do not point those tags at a missing asset.

Platform analytics is enabled. Confirm the privacy/consent decision before further external promotion; the app adds no external legal-service or model-call integration.

Published routing is configured as `/*` → `static` without `spaFallback`. This removes the application-document fallback for unknown routes and makes them return 404. Static routing supplies an empty error body, not a styled error page; a styled page or clean directory URLs would require a separately approved server upgrade. The routing configuration and checkpoint are saved, but the live public deployment must be checked after publication for root and asset availability as well as missing-route status. Check the sitemap/robots and social preview after release. Desktop and phone/tablet Chromium are locally validated; Safari remains unvalidated. The separate semajhtims.com Meridian subfolder can be refreshed independently of Manus routing and publication settings.

The December 16 staging run passed **441/441 route checks** and **186/186 browser checks on both the workspace and an independent clean-checkpoint export**. The report and machine-readable evidence are in `STAGING_VERIFICATION_2026-12-16.md` and `verification/`. These results apply to the isolated strict-static staging environment, not the existing hosted deployment. No publication was performed.

Keep the synthetic-data and interactive-concept boundaries in the publishing description. The image file is not a claim of certified security or production enforcement.

Run the deliverable checker on explicit browser files and export ZIP if desired. It checks local HTML/CSS assets, JSON specimens, CRC and hashes; it is a consistency tool, not a production security audit.
