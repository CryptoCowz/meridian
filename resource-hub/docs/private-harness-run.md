# Run guide

<!-- guide-refresh-2026-12-24 -->

> **Current implementation guide — reviewed 27 December 2026.** Original research/source dates remain labeled; this refresh updates the prototype response, not the external evidence base. The private harness instructions and its **135/135 historical local checks** describe the separate synthetic test lab; they are not rerun or certified by this guide refresh. Current guide material must not conflate its identity/permission/write checks with the public prototype's **40/40 audit regression checks** or **179/179 local resource-hub checks** (the dated 150/152 public-release record is separate). Start the lab only on loopback, keep credentials and tenant data out of fixtures, and keep controlled writes synthetic. Search the current hub using “private harness” for the run/architecture pair. The public resource archive includes a separate private synthetic-harness download; it is not a live legal integration or evidence of completed migration.

## Current guide scope — 27 December 2026

Four current implementation guides were refreshed on 27 December 2026. The private lab retains its separate frozen acceptance record; this date does not certify new harness or production results.

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

## Quick start (no network or installation required)

Requires Python 3.11+ and the Poppler `pdftotext` executable. On macOS: `brew install poppler`; on Debian/Ubuntu: `sudo apt-get install poppler-utils`.

```sh
cd integration-harness
python3 -m harness test
python3 -m harness serve --port 8099
```

Open `http://127.0.0.1:8099/`. The listener is hard-coded to IPv4 loopback. Stop with Ctrl+C. There is no public-host, authentication-bypass, external-connector or publishing setting.

## Independent unit tests

```sh
PYTHONPATH=. python3 -m unittest discover -s tests -p 'test_*.py' -v
```

These 11 tests check manifest counts, file checksums, realistic PDF size, original-source preservation, the identity/workspace matrix, approval ownership, expiry, scope, single use, forged tokens, actor isolation and the disabled write gate.

## Browser acceptance

Use the existing Playwright installation with Chromium, then start the preview as above in another terminal:

```sh
PYTHONPATH=. python3 tests/browser_acceptance.py
```

The test uses `http://127.0.0.1:8099` and `/usr/local/lib/python3.12/dist-packages` and `/usr/bin/chromium` by default. Adjust those two environment-specific paths for another machine. Results: `verification/browser-results.json` and `.log`; screenshots: `verification/private-lab-390.png`, `-768.png`, `-1440.png`. Browser fixtures reset to read-only at start; write mode is closed again after the test. Do not run two write-mode browser suites at the same time: the private store is intentionally a shared in-memory demonstration.

## Optional fixture regeneration

```sh
python3 -m pip install -r requirements.txt
python3 generate_fixtures.py
```

This deletes and recreates only `fixtures/content/` (synthetic files), then rewrites `fixtures/manifest.json`. Generated browser/API write versions live in subdirectories of that same folder and are removed. Regeneration requires ReportLab, Pillow and a local TrueType font. Included content works without installing those libraries.

## What to inspect

**Stage 1:** search; inspect operative v12 and historical v11; view SHA-256 citations; inspect the scanned exhibit; pin/check review; download the original. A historical citation remains pinned to its original version/checksum.

**Stage 2:** switch identities and use Run selected-identity probes. Partner has Atlas plus simulated SPM. Associate cannot read privileged notes or SPM. Client only receives client-room client-safe sources. Administrator has no content entitlement. Revoked cannot establish a session. Permission denials do not expose titles or bytes.

**Stage 3:** inspect unique-document/version counts, real file formats, sizes and document uncertainties. The scanned exhibit abstains. The 160-page, 2.39 MB appendix exercises size and realistic PDF text. No transaction dataset or legal accuracy claim is made.

**Stage 4:** Enable mock writes; select Board Consent; request approval; supply a reason; commit. A receipt contains job and approval IDs. Repeat the idempotency key to return the same receipt, not a duplicate. For a new version, pin a review first, commit a new version, then check freshness to see invalidation. Select the agreement, new version, simulate a lost response, and reconcile the original job. **Never retry a version blindly after an unknown outcome.** All writes remain synthetic.

**Audit:** inspect actor/document/version/job events and the local checksum verification. It is not a signed durable production audit.

**Run all four stages:** this executes the same 55 independent checks against a fresh ephemeral loopback server, even when the dashboard is currently read-only. It does not use or certify a live tenant.

## Verification evidence

`python3 -m harness test` saves `verification/private-test-results.json` and `.log`. The source/package manifest records hashes for delivered source files and synthetic fixtures. Unit and browser logs are included in the delivered ZIP. Counts in the delivered release evidence are frozen at packaging; a later browser run may create/remove local generated versions without altering initial fixtures.

## Troubleshooting

If sources cannot be retrieved, check the `pdftotext` executable and synthetic manifest checksums. If an identity is refused, that is intentional. If approval fails, check expiry, actor/document/version/action scope, and prior use. If the browser connection fails, confirm the private server is running on 8099 and that no unrelated service owns that port. If a version commit has an unknown outcome, use its key in `/v1/jobs/<key>` before any retry. No real tenant support is offered by this disabled live boundary.
