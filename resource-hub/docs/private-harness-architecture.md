# Architecture and test scope

## What is actually built

The harness is a private Python standard-library application with a static, dependency-free browser dashboard. `Store` reads the deterministic manifest and synthetic local files into memory. Sessions are random opaque fixture tokens; approvals are HMAC-signed, actor-bound, scoped and single-use. The API binds to `127.0.0.1` and serves only four explicit static asset paths. No production database, iManage client, model endpoint, external telemetry or legal connector is called.

```text
Private Chromium UI → loopback HTTP API → fixture permissions → checksummed source files
                                   ↘ in-memory writes → idempotency receipts → local audit chain
Independent tests → ephemeral loopback API → the same store and stage assertions
```

The store filters authorization before listing source titles or text. Administrator management is separate from content entitlement. Simulated SPM entitlement is a fixture policy, not a security-system demonstration. The client lens and underlying authorization must both permit a client-room document; the UI cannot override either gate.

## Fixture corpus

| Document | Versions | Format | Partner | Associate | Client | Main uncertainty |
|---|---:|---|---|---|---|---|
| Stock Purchase Agreement | 12, 11 | PDF | allow | deny (privileged) | deny | Historical §10.2 absent from v11 |
| Amendment | 1 | DOCX | allow | allow | deny | Separate from operative agreement |
| Board Consent | 2 | PDF | allow | allow | deny | Signing status checked separately |
| Signature Checklist | 1 | DOCX | allow | allow | deny | 5 of 8 pages uploaded |
| Disclosure Schedule | 9 | XLSX | allow | allow | deny | Synthetic document-level access wall |
| Privileged Notes | 1 | PDF | allow | deny | deny | Fictional legal work product |
| SPM Memo | 1 | PDF | allow | deny (no entitlement) | deny | Simulated SPM wall only |
| Scanned Exhibit | 1 | Scanned PDF | allow | allow | deny | OCR intentionally unavailable |
| Large Diligence Appendix | 1 | PDF | allow | allow | deny | 160 pages / 2.39 MB |
| Duplicate-Title Exhibit | 3 | PDF | allow | allow | deny | Distinct identifier despite same title |
| Missing-Metadata Draft | 1 | PDF | allow | allow | deny | Do not infer jurisdiction |
| Client-Safe Deal Summary | 1 | PDF | deny (no workspace) | deny | allow | Only client-safe content |
| Client Consent Record | 1 | DOCX | deny (no workspace) | deny | allow | Fictional consent only |

**13 unique documents; 14 version records.** Administrator has no content workspace. Revoked identity cannot establish a session. No real person, client, transaction, signature or authority is represented.

The OOXML files are genuine ZIP-based document packages readable by `zipfile`; the PDFs are genuine PDF documents readable by Poppler. These are realistic format fixtures, not a large transaction corpus or benchmark dataset. All sources and generated versions carry a fictional-material watermark.

## Write semantics

Writes default closed. Enabling writes is a new **in-memory fixture store**, not a persisted production action. Approval reasons must be nonempty. Only permitted human fixture roles can authorize writes. Approvals expire after 120 seconds, match actor/document/base-version/action, and are consumed once.

The idempotency key is stored before the simulated lost response. Repeating the same action with the same actor, document and key returns the original receipt; it cannot bypass a new approval by guessing another actor's key. Reconcile an unknown outcome using `GET /v1/jobs/<key>` before retrying. A successful new version never overwrites its base. `drop_after_commit` exists only for tests and the explicit dashboard demonstration.

A local checksum chain includes actor, document, version, job, approval and source/result checksums. It detects direct record tampering. It is **not signed, not durable, not an immutable server-side production ledger**, and cannot prevent an attacker who can rewrite the entire chain. Production receipts require protected durable storage, access controls, signing/key management and independent verification.

## Independent acceptance counts

Run `python3 -m harness test` for the 55 checks across the four stages. Run the standard-library unit tests for 11 additional regressions, and `tests/browser_acceptance.py` for 69 browser/responsive checks, including navigation and header occlusion. Final local total: **135/135 checks**. These tests prove local fixture behavior only. They do not verify live iManage API compatibility, tenant entitlements, genuine ACL/SPM implementation, legal accuracy, scale or production durability.

## Live onboarding after a new authorization

1. Obtain a tenant-approved test library and a named execution identity. Have the firm's administrator enable the application. Confirm OAuth grant/refresh-token policy, supported scopes, service-account qualifications, licensing, version and Universal API reference.
2. Map the synthetic normalized adapter contracts to that exact API reference. Preserve authorization before metadata/passages are returned. Treat ACL, ethical walls/SPM and effective access as server-side controls, not client UI filters.
3. Confirm the approved network path. For on-premises iManage, use an approved proxy or private-network route; do not assume open internet reachability. Separate interactive quotas from bulk extraction and respect tenant/endpoint rate-limit headers.
4. Implement writes separately behind feature flags and test-only fixtures. Require explicit approval and a rollback/reconciliation protocol. Never let automatic background retries create duplicate versions.
5. Run separate security, retrieval-quality, scale, privacy, audit-durability and tenant integration tests. The disabled `LiveIManageAdapter` guard requires an HTTPS hostname and `TEST-` library prefix, but deliberately implements no live calls and cannot confer authorization.
