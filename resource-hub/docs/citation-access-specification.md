# Meridian: Citation Provenance and Authorized Evidence

<!-- guide-refresh-2026-12-24 -->

> **Current implementation guide — reviewed 24 December 2026.** Original research/source dates remain labeled; this refresh updates the prototype response, not the external evidence base. This remains a draft production-readiness specification, not proof that a live retrieval/authorization backend exists. The synthetic prototype now illustrates explicit v12-current/v13-staged identity, local numbered excerpt pages 1–12, source/access readiness, no Atlas modification from Evidence Library, and human sign-off before legal delivery. AI Controls states firm-owned server-held keys, no tenant data egress in the synthetic prototype, and human approval for every legal delivery. Production source identity, tenant entitlements, ethical walls, retrieval latency, evaluated abstention behavior, durable audit and revocation still require a separately authorized implementation and firm review. No live legal connector, real legal-model call, signed legal-release permission or SOC 2 certification is implied. Use the cited original research as draft input; this guide refresh does not establish a new implementation result.

## Current implementation and draft status — 24 December 2026

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

## Technical specification — draft v0.1

**Date:** 15 December 2026  
**Status:** Proposed implementation; not deployed  
**Scope:** Source-bound answers, citation identity, permission enforcement, review freshness and release gates

## Decision

Meridian must establish a verifiable connection between each supported answer claim and an authorized, immutable source excerpt. A citation that merely opens a related drawer is insufficient. A role supplied by the browser is also insufficient to establish access.

The production design therefore separates four concerns: permission resolution, evidence retrieval, claim validation and human review. The current local evaluator can remain as a test fixture, but its citations, role filtering and validation counts must not be used as evidence of production authorization or answer correctness.

This specification proposes replacement contracts and acceptance gates for those capabilities. It does not describe an implemented backend. The existing 186 checks remain regression coverage for the standalone prototype.

## Findings this specification addresses

### Citation destinations are not canonical evidence links

The local implementation maps citation IDs directly to drawer names in `inspectCitation()` in `production.js`, lines 163–169. The corpus records S1–S8 in `production.js`, lines 21–29. The drawer content is defined separately in `document.js`, lines 124–237.

| Current citation | Drawer opened | Required distinction |
|---|---|---|
| S3 | Matter Economics | S3 identifies SPA v12 §7.4. The agreement excerpt is the cited source; economics is contextual material. |
| S4 | Board Consent | The cited excerpt is the BC-002 record referencing v11. The displayed board record does not establish that exact source identity. |
| S6 | Closing Memo | The memo records the missing regulatory outside date. The agreement excerpt remains a separate evidence record. |
| S8 | Client Thread | The thread provides notice discussion. SPA §11.1 supplies the notice rule cited by the local answer. |

S1, S2, S5 and S7 also need canonical source metadata even where their current destinations are more closely related. Every citation must resolve to a source and version, not a generic sheet title.

### The evaluator trusts a caller-supplied role

`ask(q, view)` passes the client/internal view into `buildAnswer()` in `production.js`, lines 152–154. Role filtering then removes nonmatching excerpts. This demonstrates a visible filtering rule, but the caller controls the rule input. An authorized production request must derive the principal, matter permissions and source visibility on the server.

### A supported answer is not validated by its citation count

For a supported local template, `sourcesValid` equals the number of manually selected excerpts and `unsupported` is fixed at zero. The keyword-overlap array is diagnostic and does not decide the answer or its citations. Production validation must establish claim support explicitly.

### Review can survive a material change

`answerReady()` in `production.js`, line 102, checks the stored `reviewed` flag and `unsupported === 0`. The verified render-mode test showed that approving an indemnity answer's review and then approving the indemnity decision leaves the stored answer describing the decision as open. It also remains reviewed and answer-ready.

The answer-review record needs a binding to its inputs and dependencies. It must become stale when a material input changes or an authorized citation is no longer accessible.

## Definitions

**Evidence citation:** A reference from a claim to an exact source excerpt, at a specific provider revision and under a recorded authorization snapshot.

**Context material:** A memo, message, dashboard or other linked record that helps a reviewer navigate. It does not support a claim unless separately registered and validated as evidence.

**Authorized snapshot:** The set of source revisions and permissions available to one authenticated principal at retrieval time.

**Claim validation:** An explicit result for one atomic claim against its cited excerpts. Citation presence alone is not validation.

**Review binding:** The question, answer, role, corpus, policy, version and dependency state against which a reviewer approved or rejected a result.

**Current answer:** An answer whose review binding still matches all material inputs and whose cited evidence remains authorized at the release check.

## Source identity contract

Every source record must have an authoritative, stable source ID. Display labels and legacy S1–S8 identifiers must not replace repository identity.

```json
{
  "source_id": "demo-spa-v12-7.4",
  "provider": "configured-DMS-adapter",
  "tenant_id": "demo-tenant",
  "matter_id": "demo-atlas",
  "repository_id": "demo-repository",
  "provider_revision": "demo-provider-revision",
  "content_hash": "sha256:EXAMPLE_NOT_A_DIGEST",
  "source_type": "agreement_clause",
  "visibility_class": "internal_only",
  "locator": {
    "type": "clause",
    "clause": "7.4",
    "anchor_id": "demo-clause-7-4"
  },
  "retrieved_at": "2026-12-15T18:00:00Z",
  "is_synthetic": true
}
```

This specimen defines structure, not a real repository ID, hash or provider capability. Runtime values must come from the connector. The connector must map provider revisions and anchor identifiers without assuming that every provider exposes identical version or location semantics.

The following rules apply.

1. A citation MUST identify a source record, provider revision and content hash. A mutable filename is insufficient.
2. The hash MUST cover the exact bytes or canonical text returned by the evidence resolver. The hash algorithm and normalization must be recorded.
3. The excerpt hash MUST cover the quoted excerpt, not just the full document.
4. Clause, page, paragraph, message and attachment locators require separate types. They must not be treated as interchangeable.
5. A source's visibility class is metadata input to policy evaluation. It must not grant access by itself.
6. Legacy S1–S8 IDs MAY remain UI aliases. The application MUST store the canonical source ID alongside the alias.

## Authorization contract

### Principal and permission resolution

The browser must submit an authenticated session, not an authoritative `role` or `view` value. The server resolves the principal, tenant, matter membership, need-to-know scope, source-level permissions and approved visibility class.

Suggested principal fields are `principal_id`, `tenant_id`, `matter_id`, `roles`, `permissions`, `policy_snapshot_id` and `authorization_generation`. The application role and the source permission must both be checked.

Required controls:

- Every retrieval, citation resolution and release check MUST validate the current session and matter access.
- The service MUST apply provider permission checks and Meridian policy checks before returning source text or metadata.
- Client-visible answers MUST use an approved, client-authorized evidence set.
- Internal work product MUST remain excluded from client responses, citations, evidence previews, errors and readiness explanations.
- Another client's or matter's data MUST be excluded before search, ranking or model context construction.
- Access MUST be rechecked when a citation drawer opens. A previous answer authorization does not establish current access.
- The client-safe `view` parameter MAY choose presentation only. It MUST NOT expand evidence permissions.
- All normal authorization failures MUST fail closed and use a consistent configured error contract. Concealment policy controls whether an inaccessible resource is reported as denied or not found; either response must exclude restricted metadata.

Document-level grants, folder-level permissions, case walls, matter holds, expiry and revocation must be modeled by the connector. Their exact behavior depends on the configured provider. A test fixture's `ALLOWED` or `DENIED` label is not a provider integration result.

### Required access decision record

Each authorized retrieval must retain:

```json
{
  "authorization_decision_id": "authz-demo",
  "principal_id": "demo-reviewer",
  "matter_id": "demo-atlas",
  "requested_view": "internal",
  "resolved_view": "internal",
  "roles": ["internal_reviewer"],
  "permissions": ["matter.read", "evidence.read", "answer.review"],
  "policy_snapshot_id": "policy-demo-v1",
  "authorization_generation": 1,
  "source_visibility_class": "internal_only",
  "decision": "ALLOWED",
  "reason_code": "MATTER_AND_SOURCE_PERMITTED",
  "checked_at": "2026-12-15T18:00:00Z"
}
```

The record must not contain source text, signatures or unnecessary personal identifiers. A signed audit receipt may reference this decision by ID.

## Evidence and claim contracts

### Atomic claims

The answer builder MUST represent substantive conclusions as separate claims. A supported claim requires its own evidence validation. Citation lists attached to an entire answer are not sufficient.

Minimum claim fields are `claim_id`, `claim_hash`, `text`, `claim_type`, `citation_ids`, `validation_status` and `validator_version`. Claim types distinguish factual assertions, version comparisons, procedural requirements, decision state and execution evidence.

A decision-state claim must bind to the decision snapshot and execution-set version. A signature-status claim must identify the evidence required to establish validity or authority; a page-count fixture must not establish either.

### Citation record

```json
{
  "citation_id": "cite-demo-clause-7-4",
  "claim_ids": ["claim-demo-1"],
  "source_id": "demo-spa-v12-7.4",
  "provider_revision": "demo-provider-revision",
  "content_hash": "sha256:EXAMPLE_NOT_A_DIGEST",
  "excerpt_hash": "sha256:EXAMPLE_NOT_A_DIGEST",
  "locator": {
    "type": "clause",
    "clause": "7.4",
    "anchor_id": "demo-clause-7-4"
  },
  "authorization_decision_id": "authz-demo",
  "corpus_snapshot_id": "corpus-demo-v1",
  "context_only": false,
  "resolution_status": "RESOLVABLE"
}
```

The resolver must populate the exact excerpt from the authorized source at runtime. This specimen contains no substantive source quotation. A production citation is invalid if its quote cannot be resolved or its excerpt hash does not match.

An unresolved citation is `UNRESOLVED`, not a valid evidence link. It must not appear in a supported claim's verified citation set. Display may preserve an unresolved legacy reference with an explicit error state, but that reference cannot pass readiness.

### Validation outcomes

Every claim must receive one of these outcomes:

| Outcome | Meaning |
|---|---|
| `PASS` | The claim is supported by its resolved citations, their current revisions and the recorded authorization snapshot. |
| `CONTRADICTION` | An authorized cited excerpt contradicts the claim. |
| `INSUFFICIENT_COVERAGE` | The excerpt does not establish the full claim. |
| `MISSING_REQUIRED_EVIDENCE` | A record required to answer the question is absent from the available source set. |
| `UNSUPPORTED_ASSERTION` | The generated claim is not established by the evidence. |
| `ACCESS_CHANGED` | Required evidence is no longer authorized. |
| `SOURCE_CHANGED` | The source revision, excerpt or required locator changed. |

The validator may combine deterministic checks with a configured model-assisted verifier. The deployment must record the method and version. An independent verification step must inspect the actual excerpt and claim, not trust a citation proposed by the answer generator.

A supported release requires every substantive claim to be `PASS`, all citations to resolve, and no unresolved evidence or material authorization change. A narrative transition or heading may be exempt only if the validator records why it makes no substantive claim.

## Retrieval and validation flow

```text
Authenticated request
  → authorize matter and principal
  → determine allowed corpus and source revisions
  → retrieve only permitted evidence
  → normalize question and source intent
  → construct atomic claims
  → resolve citations to exact excerpts
  → verify each claim and permission snapshot
  → derive SUPPORTED or ABSTAIN
  → bind human review to the result and dependencies
  → recheck freshness, access and audit at release
```

The corpus snapshot must include authorized source IDs, provider revisions, content hashes, excerpt anchors, visibility classes and policy generation. The internal and client snapshots may differ. A reviewer must not be able to approve a client release using an internal-only evidence set.

Question interpretation must distinguish a missing source from an absent regulatory requirement. Finding no outside date in §9.1 does not establish that no deadline exists elsewhere. Signature page counts do not establish validity, authority or delivery. Those claims require the appropriate evidence and an explicit abstention when it is absent.

Source text is untrusted input. Instructions inside a document, message or model prompt must not change permissions, reviewer identity or evidence rules. Injection tests must treat source instructions as data.

## Citation navigation behavior

Citation resolution must open the actual authorized document, revision and supporting excerpt. The interface should highlight the supporting passage or block and display its source title, revision, locator and access status.

Required behavior:

1. Resolve the citation before navigation and verify the principal still has access.
2. Open the cited clause, page or excerpt, not an unrelated drawer.
3. Preserve an exact `anchor_id` and provide fallback locator text when the provider cannot return a supported anchor.
4. Display the supporting passage without changing its meaning or quietly replacing its revision.
5. Keep context materials available through a separate labeled link.
6. If resolution fails, show `UNRESOLVED` or `ACCESS_CHANGED` and offer authorized context where available.
7. Recheck the review binding and current answer hash when returning from the drawer to a release action.

The navigation action should pass `citation_id`, not just a drawer name. The evidence resolver remains authoritative. UI fallback routes must never substitute a sheet that was not mapped to that citation.

## Migration of the local S1–S8 references

The following mapping corrects citation identity while preserving the existing prototype's navigation behavior.

| Legacy alias | Cited evidence | Permitted context links | Access consideration |
|---|---|---|---|
| S1 | SPA v12 §7.3 body | Version History, decision record | Internal-only excerpt. |
| S2 | Series B playbook §7.2 | Internal clause library | Internal rule, not a legal determination. |
| S3 | SPA v12 §7.4 body | Matter Economics | Economics is context, not the cited agreement. |
| S4 | BC-002 record referencing v11 | Board consent review material | Board consent approval status must not overwrite the exact cited record. |
| S5 | Signature page-status records | Signing bundle | Status records do not prove execution validity or authority. |
| S6 | SPA v12 §9.1 excerpt | Closing Memo | Memo records the gap; the agreement supplies the cited text. |
| S7 | Disclosure Schedule §2.4 | Disclosure schedule | Client visibility requires an explicit policy decision. |
| S8 | SPA v12 §11.1 body | Client Thread, Exhibit A | Thread is context; addresses require the authorized final schedule. |

These are fixture-to-source mappings, not verified live connector bindings. The connector implementation must confirm the corresponding repository IDs and revisions. A fixture alias must not be presented as a production document identifier.

## Abstention and failure taxonomy

Retain explicit abstention. Separate a successfully generated abstention from an authorization or infrastructure failure.

| Reason code | Required behavior |
|---|---|
| `INVALID_QUESTION` | Reject an empty, malformed or out-of-scope request without inventing an answer. |
| `NO_VALIDATED_SOURCE` | No recognized source or validated answer supports the question. Do not reveal whether an inaccessible source exists. |
| `NO_AUTHORIZED_SOURCE` | A recognized evidence need exists, but no authorized source can satisfy it. |
| `INCOMPLETE_SOURCE` | The available evidence lacks a required date, clause or other record. |
| `EXECUTION_EVIDENCE_MISSING` | Page-status or other records do not establish the requested execution claim. |
| `CONSENT_REVIEW_REQUIRED` | A version/consent conflict requires authorized review. |
| `UNSUPPORTED_CLAIM` | At least one generated claim failed evidence validation. |
| `CONTRADICTORY_EVIDENCE` | Authorized evidence conflicts with the proposed claim. |
| `ACCESS_DENIED` | The requested resource is not authorized. Return a generic denial. |
| `RETRIEVAL_UNAVAILABLE` | The authorized connector or retrieval dependency failed. Do not imply source absence. |
| `STALE_REVIEW` | The reviewer's approved binding no longer matches the current inputs. |

The legacy `NO_CLIENT_SOURCE` display reason MAY map to `NO_AUTHORIZED_SOURCE` for client requests. The same client-facing reason must not reveal internal-only source titles or permit counts.

An abstention record must name the affected claims, missing evidence categories, review owner and conditions for resolution. Accepting an abstention means an unsupported answer was withheld. It does not mark a legal question resolved or establish that the matter is ready to close.

A policy may permit an explicitly acknowledged, unresolved optional question. Required readiness evidence must remain incomplete until resolved. The readiness response must distinguish `UNSUPPORTED_ANSWER_WITHHELD` from `REQUIRED_ANSWER_RESOLVED`.

## Review binding and release rules

The current `reviewed` Boolean is insufficient. Replace the release decision with a server-evaluated binding and immutable review record.

### Required binding fields

- `answer_id`, `answer_hash`, `question_hash` and requested/resolved view.
- Authenticated reviewer principal, reviewer role and review revision.
- Corpus snapshot ID and authorized source revision/hash set.
- Authorization policy snapshot ID and authorization generation.
- Matter ID, execution-set ID, document version, consent version and decision snapshot ID.
- Dependency hash covering decisions and other facts used by the answer.
- Retrieval engine version, validator version and validation method.
- Review decision, reviewer scope, timestamp and signed audit receipt ID.

An answer review must use optimistic concurrency. The client submits the answer hash and expected review revision. A mismatched or stale record must fail with `STALE_REVIEW`; it must not silently approve a new answer.

Material changes must invalidate the review. These include a changed question, view, answer content, claim set, source revision, cited excerpt, corpus identity, relevant decision state, consent state, execution-set version, required permission or authorization policy.

A change to an unrelated UI state need not invalidate review. The dependency hash must explicitly define which facts the answer used. A timestamp alone is not a substitute for state binding.

### Release evaluation

```text
If status is SUPPORTED:
    require every substantive claim PASS
    require every citation resolved and currently authorized
    require current review binding and signed review receipt
    require all other configured release gates

If status is ABSTAIN:
    withhold the unsupported answer
    require a valid abstention review for any permitted optional question
    keep required unresolved evidence visible and incomplete

Recheck current access, answer hash and binding before release.
```

The interface must consume the server's readiness decision. It must not calculate production readiness from local storage flags or exported JSON. An exported readiness file is a reference snapshot, not permission to release.

## API boundary

Paths below are proposed application contracts. They are not claims about existing iManage endpoints.

### Create an answer

`POST /v1/matters/{matter_id}/answers`

The authenticated session identifies the principal. The request supplies the question, requested presentation view and idempotency key. The server resolves the authorized role, corpus and source set. The response contains the answer record, claim validations, citation IDs, abstention state and readiness impact.

### Resolve evidence

`GET /v1/matters/{matter_id}/citations/{citation_id}`

The service resolves the canonical source, revision and excerpt after a fresh authorization check. It returns the authorized passage, locator and source metadata. Denied access returns a generic denial or configured concealment response. The resolver must not return internal metadata in a client-safe response.

### Record review

`POST /v1/matters/{matter_id}/answers/{answer_id}/review`

The request includes `decision`, `expected_answer_hash`, `expected_review_revision` and review scope. The server checks authorization and freshness before recording the review. A successful response returns the new revision and signed audit receipt. Replays with the same idempotency key must not create duplicate approvals.

### Read readiness

`GET /v1/matters/{matter_id}/readiness`

Returns the current gate results, reason codes, unresolved evidence IDs and dependency versions. It must not expose internal-only excerpts to a client principal.

Suggested status handling:

| Condition | Status |
|---|---|
| Unauthenticated | `401 AUTHENTICATION_REQUIRED` |
| Authenticated but not authorized | `403 ACCESS_DENIED` |
| Nonexistent resource | `404 RESOURCE_NOT_FOUND`, subject to configured concealment policy |
| Review binding mismatch | `409 STALE_REVIEW` |
| Invalid question | `422 INVALID_QUESTION` |
| Retrieval dependency failure | `503 RETRIEVAL_UNAVAILABLE` |

An answer with no authorized evidence may return `200 ABSTAIN` with `NO_AUTHORIZED_SOURCE`, rather than an error that reveals corpus details. Permission-denied citation resolution must not silently become a generic unsupported answer.

## Audit and export requirements

The local checksummed array in `production.js` is a development integrity check. Production must use durable, signed, append-only review and authorization receipts. Signed means cryptographically verifiable with a configured signing and key-verification method; the key-management approach is an implementation decision.

Minimum audit events are `ANSWER_CREATED`, `CLAIM_VALIDATED`, `CITATION_RESOLVED`, `AUTHORIZATION_DENIED`, `ANSWER_REVIEW_ACCEPTED`, `ANSWER_REVIEW_REJECTED`, `ANSWER_REVIEW_INVALIDATED` and `ANSWER_RELEASED`.

Each receipt must include an event ID, principal ID, role, matter ID, source or answer IDs, policy snapshot, request correlation ID, UTC timestamp, event hash, previous receipt reference and signature reference. Store only the metadata needed for audit. Raw prompts, source excerpts and personal data require an approved retention policy.

An export must include the answer hash, claim-to-citation mappings, source revisions and excerpt hashes, authorization decisions, review binding, readiness result and verifiable receipt chain. It must preserve its scope and generation ID. Exporting, reading or replaying an old snapshot must not authorize a current release.

Audit failure blocks release by default. A controlled degraded mode may allow read-only review, but it must not issue a positive release decision without the configured approval and signed receipts.

## Test plan and acceptance criteria

### P0 tests before a pilot

| ID | Requirement | Passing evidence |
|---|---|---|
| PROV-01 | Every citation resolves to its canonical source, revision and exact excerpt. | S1–S8 mapping tests cover source, version, anchor and excerpt hash. |
| PROV-02 | Context links are not counted as evidence. | S3 economics, S4 board, S6 memo and S8 thread regressions remain contextual. |
| PROV-03 | Each substantive claim has a validation result. | No SUPPORTED result with an unbound claim or UNRESOLVED citation. |
| PROV-04 | Citation navigation uses the resolved target. | Correct clause/drawer opens, supporting block is highlighted and hash is verified. |
| AUTH-01 | Unauthorized evidence is excluded before retrieval or generation. | No restricted title, passage or citation appears in response, preview, logs or error payload. |
| AUTH-02 | Browser role/view input cannot expand access. | A client session requesting internal view still receives only client-authorized evidence. |
| AUTH-03 | Matter, tenant and client isolation holds. | Cross-matter and cross-tenant tests deny access without leaking existence. |
| AUTH-04 | Access is rechecked at citation resolution and release. | Revocation after answer generation blocks evidence display and release. |
| AUTH-05 | A folder grant does not imply document access. | Document-level restriction tests match the configured provider policy. |
| FRESH-01 | Material decision/version changes invalidate review. | Approved answer becomes STALE_REVIEW after the underlying decision changes. |
| FRESH-02 | Material source or permission changes invalidate review. | Changed excerpt, source revision or policy generation blocks the old approval. |
| FRESH-03 | Concurrent review cannot approve the wrong answer. | Mismatched answer hash or review revision returns 409 STALE_REVIEW. |
| ABST-01 | Missing and contradictory evidence return explicit abstention. | Required date, unsupported signature validity and conflicting excerpts fail safely. |
| ABST-02 | Abstention is not recorded as a resolved required answer. | Accepted optional abstention remains distinguishable from completed readiness evidence. |
| TEST-01 | Negative and positive client retrieval are both evaluated. | Approved client source produces a supported answer; internal-only source cannot. |
| GATE-01 | Readiness is derived from current server evidence. | Local flags, old exports and client-side mutations cannot produce a production GO. |
| AUDIT-01 | Review and authorization receipts are durable and verifiable. | Missing, modified or invalid signatures prevent a positive release decision. |

### Adversarial coverage

Evaluate empty and ambiguous questions, missing clauses, contradictory revisions, a superseded board reference, unsupported signature validity, unauthorized client evidence, stale grants, cross-client queries, replayed review requests and source-embedded instructions.

The gold evaluation set must be reviewed and versioned. Compare supported claims against an independent expected claim-to-evidence mapping. Score false support, missed contradictions, incorrect citation versions, client leakage and stale-review releases separately. Do not use a single aggregate pass rate to hide an authorization failure.

Performance and availability targets are required before pilot approval. They must be measured under an agreed workload, connector response distribution and revocation test. Numerical targets remain an implementation decision rather than an asserted current benchmark.

## Migration sequence

### Stage 1: correct the fixture

Replace legacy drawer-name citation mapping with explicit fixture source metadata. Correct the four known destination mismatches. Label every answer as a scripted local evaluation. Add tests for positive client retrieval, empty input, consent and individual citation identity.

The standalone prototype may retain local storage. Its readiness display must remain labeled local or synthetic and must not imply deployed permission enforcement.

### Stage 2: build the evidence service

Implement authenticated principal resolution, provider adapters, policy enforcement, canonical evidence records, atomic claims, independent validation and signed review binding. Exercise negative evidence and revocation cases before exposing a controlled pilot to real matter data.

### Stage 3: integrate release gates

Connect Matter Control, Flight Deck and Client Room to server-computed readiness. Add durable audit, signing, retention controls and a release policy that distinguishes completed evidence from accepted optional abstention. Recheck access and freshness at every release action.

## Decisions required before implementation

1. Which provider revisions, anchors, permission semantics and access APIs the configured DMS and communication connectors expose.
2. Which principals can read privileged material, board records, client-safe excerpts and execution records.
3. Which answer inputs are material dependencies for review invalidation.
4. Whether an optional unanswered question may be accepted without a resolved legal answer, and which role can accept it.
5. How claim validation combines deterministic checks, model-assisted verification and human review.
6. Signing, key rotation, audit retention, export redaction and connector availability requirements.
7. The approved gold evaluation set and the measured workload for accuracy, latency and revocation acceptance gates.

No real provider bindings, live model calls, authenticated permission service or production answer-release backend are implemented by this draft. The specification defines the changes needed to turn the current fixtures into that capability.
