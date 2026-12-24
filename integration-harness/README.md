# Meridian — private iManage integration-test harness

Four local-only stages: **read-only retrieval, adversarial permissions, realistic document fixtures, controlled writes and reconciliation**. Meridian's public portfolio application is unchanged. This is a synthetic integration test, not a live iManage connection, security certification or legal-service authorization.

Final acceptance: **55/55 integration-stage checks, 11/11 standard-library unit tests and 69/69 Chromium/responsive checks**. See `docs/ARCHITECTURE.md` for the permission matrix and production boundaries, `docs/RUN-GUIDE.md` for step-by-step use, and `verification/` for reproducible evidence and screenshots.

## Run immediately

Python 3.11+ and Poppler's `pdftotext` are required to run the included fixture tests. `reportlab` and Pillow are needed only to regenerate fixtures; generated PDF/DOCX/XLSX/scanned-PDF files are included. No database, Node.js or application backend is required.

```sh
cd integration-harness
python3 -m harness test
python3 -m harness serve --port 8099
```

Open `http://127.0.0.1:8099/`. The server binds to loopback only. Select a fixture identity, run a stage, inspect retrieved citations and version IDs, open the checksummed audit, and enable writes **for the in-memory mock only**. Human approval is explicit, expires after 120 seconds and is single-use. Controlled-write tests never use a real client document.

Run the separate browser regression:

```sh
python3 tests/browser_acceptance.py
```

Outputs: `verification/private-test-results.json`, `verification/private-test-results.log`, `verification/browser-results.json` and `verification/browser-results.log`.

## Four stages

1. **Read only:** version-pinned retrieval, source checksums, DOCX/XLSX/PDF extraction, scanned-PDF abstention, duplicate titles, missing metadata, integrity failure, citation/review invalidation and pagination.
2. **Permissions:** partner/associate/client/admin/revoked identities, workspace membership, privileged documents, restricted documents, simulated SPM, client-safe filtering and workspace-by-workspace denial. Denied responses contain no document title, passage or bytes.
3. **Realistic fixtures:** fictional stock purchase agreement, partner markup, staged amendment, board consent, signature checklist, disclosure schedule, privileged notes, SPM memo, scanned exhibit, diligence appendix, duplicate title, missing metadata and client-safe summary/consent. Everything is watermarked synthetic.
4. **Controlled writes:** disabled-write gate, valid human approval, missing/replayed approval, stale version conflicts, duplicate delivery, idempotency keys, base-version preservation, lost response after commit, reconciliation without a duplicate version, and checksummed audit-chain tamper detection.

## What was checked about real iManage access

No live connection was tested. iManage OAuth credentials are requested through the Technology Partner program or its OAuth application request form; each firm's administrator enables an app in Control Center → Settings → Applications. Verify the firm's actual version, tenant, licensing and supported Universal API reference before implementing an adapter.

Sources reviewed:

- OAuth registration and refresh-token requirements: https://nango.dev/docs/api-integrations/imanage/how-to-register-your-own-imanage-oauth-app
- Official Control Center and REST v2 search capability: https://docs.imanage.com/cc-help/10.5.4/en-US/Workspaces.html
- Application identity, service-account qualifications and reconciliation guidance: https://www.codebridge.tech/articles/imanage-api
- Production integration experience with tenant/endpoint quotas and on-premises connectivity: https://www.harvey.ai/blog/building-harveys-imanage-integration

The **mock API shapes in this harness are deliberately documented as synthetic**, not asserted to be exact live iManage request contracts. An approved live adapter must map them to the current tenant-specific API reference.

## Security and production boundary

No real credentials, client information, external model calls or network writes are included. Live iManage calls are disabled. A production adapter must be separately implemented, reviewed and tested against an authorized test library. The live boundary in `harness/adapter.py` requires explicit opt-in, an HTTPS test hostname and a library name beginning `TEST-`; it does not implement state-changing operations. It is a guardrail, not an approved iManage connector.

The audit ledger is local and checksum-linked; it is not a signed, durable, append-only production receipt. Administrator access in the fixture does not automatically confer content access. iManage's ACL/SPM policies remain authoritative in production. Meridian's local client-safe lens must never substitute for server-side retrieval authorization.

Publishing, stored Webdev routing, connectors, auto-publish, Drive permissions and the public prototype are not changed by this harness. Use only fictional test data in this local environment. Real legal documents and a real iManage tenant require a new approved pilot and security review.
