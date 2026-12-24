# Run guide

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
