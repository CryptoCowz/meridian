# Meridian: Matter Control Layer

Meridian is a synthetic, document-first governed matter control layer built on top of iManage Cloud, with no rip-and-replace. The agreement is the workspace, rather than a document image behind a dashboard. The interface is inspired by launch-console clarity.

[Live prototype](https://semajhtims.com/meridian/) · [Resource library](https://semajhtims.com/meridian/resources/) · [Buyer and pilot brief](https://semajhtims.com/meridian/pilot.html)

![Meridian’s synthetic Today workspace](social-preview.png)

**SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT.** Every party, clause, source excerpt, permission, signature record, message and historical cohort is fictional. This is a local UX and governance demonstration, not legal advice, a production case-management system or a certified security boundary. It does not connect to iManage or call a legal AI model.

## Run it locally

Clone the repository and start the dependency-free preview. The browser demo itself has no database, account, model API or API-key requirement.

```bash
git clone https://github.com/CryptoCowz/meridian.git
cd meridian
python3 build_resources.py
python3 server.py
```

Open <http://127.0.0.1:3000/>. Set `PORT` to change the default port. `index.html` also opens directly in desktop Chromium for an offline demonstration; `?render=1` gives write-free deterministic captures while retaining document interactions.

The preview server exposes `/health`, the route manifest and the generated `/resources/` library. `/guides/` redirects locally for older links. A standalone file does not reproduce server redirects.

## Six screens, one matter

| Screen | What to explore |
|---|---|
| **Today** | Risk and deadlines: a synthetic portfolio, priority matters, status and the economics capsule |
| **Active Draft** | Clauses and redlines: select references, open related material, search the outline, compare Draft/Redline/Client-safe views |
| **Approvals** | AI checks and sign-off, plus local readiness checks before a matter can show GO |
| **Client Room** | External signing and client-safe presentation without internal notes |
| **Precedents** | Public record: source-bound public-case research, filters and citation readers |
| **AI Policy** | Tenants and walls: synthetic adapter contracts, policy checks and local answer-validation boundaries |

GO / HOLD / WATCH describe this demonstration’s local state. They are not legal-release approval or evidence of production enforcement. Approvals is a review and sign-off queue, not an actual launch operation.

## Walk through the demonstration

Use the screen tabs, Next/Previous or keys 1–4 to navigate the main workflow. Precedents and AI Policy are additional screens available from the primary navigation.

1. **Approve §7.3.** Review the staged change in Active Draft and record a local human approval. Inspect the eight original signature pages.
2. **Check readiness.** Open Readiness and run six synthetic adapter checks and three access-boundary tests.
3. **Align the amendment.** Inspect the staged board record against v13. Record its local approval, confirm the signing-set restart and upload eight new pages.
4. **Review a supported answer.** Ask a source-bound question, inspect its citations and record source review. Unknown questions, missing dates, unsupported execution claims and client-only requests abstain.
5. **Examine benchmark uncertainty.** Inspect matched and excluded cohorts, median intervals and forecast uncertainty. Acknowledge the limits, then change cohort mode to see the previous review invalidate.
6. **Return to Today.** Once all four local readiness checks pass, Today and the Client Room can show GO. Reload restores the demonstration.

All 59 left-rail controls are native buttons with pointer, Enter and Space activation, visible focus and an active state. The 15 distinct destinations open local views, materials, readiness or economics. Escape dismisses the active overlay.

**Reset demo** restores baseline matter/control state and retains professional practice progress and audit. **Clear local data** requires two clicks and removes `meridian.matter.v1` and `meridian.production.v1`, along with practice state. If storage is unavailable, the demonstration falls back to memory for that session.

The economics example is synthetic calibration, not measured market fees: 32 records, a default New York cohort of 24, median $455K and interval $401K–$497K, using 3,000 deterministic bootstrap draws. The $512K and $498K scenarios are guided local scenarios. They are not live-model retraining or billing evidence.

## Professional mission readiness

The header’s **Missions 0/4** launcher opens four optional synthetic training scenarios: verify a source, pass the three local access-boundary tests, review a correctly withheld unsupported answer, and notice a benchmark review becoming stale. Source Verified, Boundary Keeper, Uncertainty Spotter and Current Record are local practice signals. No cash prizes, approval-count rankings, billable-time races or punitive streaks are awarded.

Approvals adds a five-stage demonstration strip: inspect the amendment; verify sources; test boundaries; resolve review findings; record human approval. The existing four actual readiness checks, consent and named human approval remain authoritative. Practice never changes GO / HOLD / WATCH or unlocks legal delivery. Practice is session-friendly on phones, retains keyboard focus inside the dialog and suppresses transitions with reduced motion.

The opt-in cooperative firm mission uses a fictional closing package and rejects unsafe redaction choices without ranking attorneys. The buyer evaluation checklist covers firm-owned keys, approved egress, human sign-off, source permissions, client-safe scope and retention/exit, followed by a proposed four-week read-only pilot on synthetic data with no live connectors: Week 1 discovery, a governed snapshot, then acceptance and exit. A completed four-scenario path creates **Meridian Operator: Source-Bound Review**, explicitly local product training, not legal competence, accreditation or security certification.

Practice is stored separately in `meridian.practice.v1`. Reload restores it. **Reset demo** retains it; **Clear practice progress** confirms, resets dependent demonstration gates, and retains the existing checksummed local audit. The practice JSON export includes an explicit synthetic/local-training notice. `?render=1` neither reads nor writes practice state and does not earn achievements. See [the mission guide](resource-hub/docs/professional-missions.md).

## Build the browser-only site

Python 3 and Git run the preview and builders. There is no package-manager setup for the application: Python’s standard library and the pinned, vendored Markdown renderer are sufficient.

```bash
python3 build_resources.py  # Render /resources/ and its catalog from resource-hub/
python3 build_static.py     # Export dist/ and validate meridian-prototype.zip
```

`build_static.py` also renders the resources, replaces `dist/` and writes a CRC-tested ZIP at the project root. The current export contains **246 browser files**, including LICENSE, the public marketing campaign, six final mission-readiness videos, captions and downloadable source packages. `dist/`, ZIPs and `__pycache__/` are generated outputs and are ignored by Git.

Use a static host with missing routes returning 404 and no SPA fallback. The `ns-public/.htaccess` template supplies the Network Solutions 404, media MIME-type and legacy-guide rules; it is deployment configuration, not bundled into the browser ZIP. Configure the target host’s equivalent rules and verify them after upload.

The current public site is <https://semajhtims.com/meridian/>. Do not upload, change hosting credentials or publish deployment configuration without explicit owner approval. For a different domain, update the canonical and social-preview URLs first.

## Resource library

The published library contains **33 guides** with on-page readers, fifteen videos (nine earlier walkthroughs/stories plus six mission-readiness briefings), six visual assets and four source/download packages. Search and purpose filters, role-specific starting paths and clearly labeled historical archives are built in. `/marketing/` publishes the dedicated campaign with landscape and vertical video playback, optional English captions, timestamped transcripts, original infographics and the buyer toolkit. Source-only and generated outputs remain excluded from Git.

The three historical manuals are collapsed in independent archives. Older `/guides/` links reach `/resources/` through a browser-compatible page on Network Solutions, not a claimed HTTP 301 server redirect. The demo’s shared resource links use `/resources/`.

Source files live in `resource-hub/`. Edit curated sources and regenerate the readers and manifest with `build_resources.py`; do not treat generated reader HTML as the authoritative source.

## Project map

| Path | Purpose |
|---|---|
| `index.html`, `demo.js`, `document.js`, `production.js` | The six-screen browser application and local interaction state |
| `practice.js`, `styles-practice.css` | Professional missions, local achievements, cooperative challenge, certificate boundary and buyer evaluation |
| `navigation.js`, `matter-cards.js`, `audit.js` and matching CSS | Shared navigation, responsive matter cards and presentation refinements |
| `public-case-data.js` | Synthetic case fixtures with attributed public-source URLs and excerpt locators |
| `resource-hub/` | Curated guide sources, visual assets, captions and downloadable media |
| `build_resources.py`, `build_static.py`, `vendor/markdown/` | Resource generation, static export, ZIP validation and the vendored renderer |
| `server.py`, `serve_export.py` | Source preview and export preview with local legacy redirects |
| `requirements.md`, `architecture.md` | Approved product scope and design/serving boundaries |
| `integration-harness/` | Local source/access, version/consent and governance harnesses |
| `pilot.html`, `publishing-metadata.json`, `social-preview.png` | Buyer brief and publishing assets |
| `LICENSE`, `vendor/markdown/LICENSE.md` | Proprietary source-available terms and the separate vendored-renderer license |
| `verification/`, `instructional-videos/` | Dated acceptance evidence and instructional-video production sources |

## Contributor setup

You need Python 3, Git and a local Chromium installation. Use a virtual environment for test dependencies. The current suites are validated in desktop and phone/tablet Chromium at widths from 320–1440px; Safari and screen-reader behavior are not validated.

```bash
python3 -m venv .venv
source .venv/bin/activate             # Windows: .venv\Scripts\activate
python3 -m pip install -U pip
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
```

The launcher uses Playwright’s installed Chromium by default. On Linux it prefers an existing `/usr/bin/chromium` for compatibility. Override it with `MERIDIAN_CHROMIUM=/path/to/chromium` when needed.

`integration-harness/requirements.txt` contains only optional PDF/fixture-generation dependencies; it is not the browser-test dependency list.

### Run the acceptance suites

The tests are standalone Python scripts, not pytest tests. Run only reviewed local code: several scripts use `--no-sandbox` and should not be run against an untrusted fork. Build the resources before starting the preview. Open a separate terminal for each server.

```bash
# Terminal 1: source preview on port 3000
python3 build_resources.py
python3 server.py
```

```bash
# Terminal 2: source and offline browser acceptance
python3 test-final.py                    # offline index.html; 186 checks
python3 test_navigation.py               # port 3000; 390 checks
python3 test_expansion.py                # port 3000; 58 checks
python3 test_matter_cards.py             # port 3000; responsive cards at five widths
python3 test_practice.py                 # port 3004; 38 professional-mission checks
```

```bash
# Terminal 3: plain static export on port 3002
python3 build_static.py
python3 -m http.server 3002 --bind 127.0.0.1 --directory dist
```

```bash
# Terminal 4: export acceptance with the local /guides/ redirect contract
python3 test_audit.py                    # port 3002; 40 checks
python3 serve_export.py                  # port 3003; PORT can override it
python3 test_resources.py                # port 3003; 182 checks
```

The December 30 mission-readiness run used a fresh static host for the rebuilt `dist/`. All six browser suites passed: **186 + 40 + 390 + 58 + 182 + 38 = 894 checks**. The published marketing release adds **51/51 public campaign checks** and **203/204 hub checks**; the remaining local Python-host assertion is the historical `/guides/` HTTP redirect, which the production rewrite verifies separately. Public tests cover all six MP4 byte identities, captions, transcripts, ZIPs, optional caption toggles, real playback/pause, toolkit links and four responsive widths. The professional suite covers real UI actions, negative redaction, persistence, reset/clear, four responsive widths, keyboard focus/containment, reduced motion, no external runtime requests and write-free render mode. This is synthetic local acceptance, not a production security or legal-release assessment.

The output files under `verification/` record the latest local runs. Numeric totals are test counts, not a claim of hosted performance or production readiness. Use `MERIDIAN_URL` only with the reviewed suite that supports it. Run `python3 verify_staging_routes.py --help` for the isolated strict-404 route checker.

Optional `test_live_interactions.py`, `test_responsive.py` and `test_guide_refresh.py` cover additional interaction, responsive and guide-catalog checks. Check their entry points and environment variables before running them; they are not part of the four-server sequence above. Fixture regeneration additionally needs `pip install -r integration-harness/requirements.txt`; it rewrites committed benchmark outputs, so inspect the diff afterward.

After a publication, run the read-only UX scan. It defaults to the public origin and can target a local export:

```bash
python3 ux_scan.py
python3 ux_scan.py --base-url http://127.0.0.1:3003/
```

The scan writes `verification/ux-scan/report.md`, `verification/ux-scan/results.json` and homepage screenshots at 390, 768 and 1440. It checks overflow, covered navigation, console errors, same-origin asset failures, images, download sizes, 14-day pilot wording, serious or critical axe findings, and stale plain-URL caches. Stylesheet, script and image tags use content-hash `?v=` values. Refresh those tags with `python3 cache_bust.py` after changing a referenced file, or regenerate readers with `python3 build_resources.py`.

## Production boundary

Six adapter contracts, three policy tests, citation navigation, answer validation and checksummed audit demonstrate a local pattern. They do not establish live-provider authorization, authenticated identity, independent claim correctness, durable signed receipts or real execution evidence. No live iManage, Outlook, Teams, Billing, SPM or Client Room connection is implemented.

Production would need server-side permissions before retrieval, canonical source/revision/excerpt identity, atomic claim validation, freshness-bound review invalidation, durable signed append-only audit and governed historical cohort data. `resource-hub/docs/` includes the proposed citation/access contract; it is not an implemented production backend.

## Contribute

Meridian is proprietary and source-available; no permission to fork for redistribution or modify it is granted by default. Contact the owner before proposing a change and obtain prior written permission for any source contribution or patch. A public issue can describe a proposal, but neither an issue nor an unanswered request grants rights. Keep any authorized change limited to reviewed source, fixtures, assets and evidence; never commit credentials, hosting passwords, private keys or new live integrations.

Regenerate `dist/` and resource readers when their sources change. Leave historical dated evidence intact unless explicitly correcting a documented error. New claims should distinguish a guided demonstration from a measured production capability. Browser regressions should retain pointer and keyboard coverage.

The selected license is proprietary, source-available and all rights reserved: see [LICENSE](LICENSE). Personal, non-commercial inspection and local evaluation of the unmodified synthetic demo are permitted; external hosting, commercial use, deployment, modification, redistribution and derivative or competing distributions require prior written permission. Repository visibility does not create an open-source license. Third-party components retain their separate licenses.

## Publication record

<details>
<summary>Current public checks and dated limitations</summary>

The professional-mission release was published on 30 December 2026 at the public origin. The January 1, 2027 repair covering hub downloads, guide readers, toolkit images, sharing previews and tablet layout went live on January 1, 2027 at 2:26 PM ET and was verified by hash. Hosted security/WAF 465 responses remain an unresolved hosting issue; no host rules were changed for this release.

The December 25 Network Solutions release check used cache-busting HTTPS GET and SHA-256 comparisons for all 152 exported files. All 150 runtime assets matched the local release, including the demo, hub, readers, videos, captions and downloads. Overall result: **150/152**, not 152/152.

Two ancillary exceptions were recorded: the unreferenced legacy root `styles.css` differed from the local export, and maintainer-only `build_benchmark.py` returned a host-blocked error. Neither affects current runtime functionality. Missing routes returned 404 and canonical lesson video delivery returned a valid MP4 range response. Temporary FTP credentials were removed after the upload.

Evidence: [public release verification](verification/network-solutions-public-release-verification.json), [front-door completion record](verification/front-door-refresh-plan.md) and [playback/MIME checks](verification/network-solutions-mime-playback-verification.json).

The separate Manus deployment and publishing metadata describe an earlier publication checkpoint. Its analytics and hosting settings are separate from the self-contained local application. Confirm the active target, consent and current route behavior before any new publication. December 16/17 staging reports are historical; see [the staging record](STAGING_VERIFICATION_2026-12-16.md).

</details>

## License and contact

Copyright © 2026 CryptoCowz. All rights reserved. [Read the proprietary source-available license](LICENSE). Use the [GitHub issue tracker](https://github.com/CryptoCowz/meridian/issues) for project questions and requests for written permission; an issue alone does not grant permission.
