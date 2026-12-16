MERIDIAN — FOUR-SCREEN FLOW / LOCAL PRODUCTION-GAP HARNESS

Open meridian-flow.html in a modern desktop browser. Tested in Chromium.
Order: Command → Matter Control → Flight Deck → Client Room.
Use step tabs, Next/Previous, arrow keys or keys 1–4. No server, installation,
API key or network connection is required. All fonts are bundled locally.

01 COMMAND
The queue ranks decisions by deadline and consequence. Project Atlas opens Matter Control.
Source health replaces the former blockchain/proof-ledger framing.
Core decisions and production controls both contribute to GO / HOLD.

02 MATTER CONTROL — INTERACTIVE DOCUMENT
- Click a clause in the paper or outline. The contextual inspector shows its summary,
  AI issue, related materials, source trace and actions.
- Inline section references change the clause. Defined terms call their source sheet.
- Draft, Redline and Client-safe views are interactive. Client-safe removes internal
  notes, playbook rules, source notes and the internal peer percentile.
- Search the outline by clause number or term. Enter selects a match; search keys
  do not change screens.
- Related materials and material links open a right-hand source drawer with Back and
  Escape. Tabs in the disclosure schedule are interactive.
- Ask Meridian provides deterministic local answers labelled DEMO · SOURCE-BOUND.
  No live model is called. Approve the 3× cap in §7.3 to stage v13; v12 remains unchanged.
- Readiness opens the four production-gap controls.

03 FLIGHT DECK
The AI plan, six sources, three findings and human review are inspectable.
Use DEMO → Complete AI review to complete the local run; then approve the review.
Approval stays gated by review completion.

04 CLIENT ROOM
Status, requests, documents, messages and client budget health.
The same forecast appears through a client-safe lens without internal margins,
utilization, write-offs or privileged work product.

PRODUCTION-GAP CONTROLS — MATTER CONTROL → READINESS

01 SOURCES & ACCESS
- Six read-only adapter contracts: iManage, Outlook, Teams, Billing, SPM and Client Room.
- Run adapter checks; then run three local permission-boundary tests.
- Two deny cases and one allow case demonstrate internal work product cannot leak
  through an external-client request. Server-side enforcement is a production dependency.
- The local audit records actions, actors, objects, outcomes, timestamps, sequence
  and checksum links. Export writes a readiness JSON download, including source,
  access, version, answer, benchmark and audit state. This is not WORM or signed evidence.

02 VERSION & CONSENT
- v12 is the current agreement body; v13 is the approved-change record, not a silent rewrite.
- After approving §7.3: align BC-002 to v13, record board approval, and start the v13 set.
- Starting the v13 signing set requires two clicks, supersedes prior demo pages and
  resets the signature count to zero. Upload pages 1–8 again for the new set.
- A board record or signing set referencing another version blocks closing readiness.

03 VALIDATED ANSWERS
- Run retrieval and validation against eight synthetic source excerpts.
- Supported answers show source IDs and a valid-source count. Click a citation to open
  the linked document material.
- Record source review before closing readiness. Accepted abstention does not prove the
  underlying question is answered; it records that no unsupported answer is released.
- Regulatory outside date: INCOMPLETE_SOURCE. Signature status: EXECUTION_EVIDENCE_MISSING.
  Unknown question: NO_VALIDATED_SOURCE. Client-only request without authorized evidence:
  NO_CLIENT_SOURCE. The local evaluator is not a live model or legal research service.

04 BENCHMARK UNCERTAINTY
- 32 synthetic records; default match: NY, Series B preferred financing, SPA, $250K–$750K,
  closed, excluding 1.5× IQR outliers. Default n=24; all-jurisdiction n=25; outlier n=26.
- Median $455K (95% CI $401K–$497K). Forecast $512K: P83 (95% interval P65–P96).
  Forecast $498K: P70 (95% interval P52–P87).
- Three open matters, two outliers and five outside-match matters are excluded from the default.
- 3,000 deterministic bootstrap draws, reproducible from benchmark-data.csv via build_benchmark.py.
- Toggle modes and rerun; changing a mode invalidates the previous review. Open Cohort audit
  for matched IDs, outlier IDs and uncertainty limits. Acknowledge limits to complete the check.
- These are synthetic calibration results, not measured market fees or billing guarantees.
  Analysis modes do not retrain or change the guided flow's $512K/$498K scenario.

CLOSING WORKFLOW
Approve §7.3 → align/record v13 board consent → restart signing set → upload eight v13 pages
→ complete AI review and approve human review → verify sources/access → review answer
→ run/review benchmark uncertainty → GO. The Client Room explains remaining control checks.

SHARED STATE AND LOCAL STORAGE
- Demo decisions, messages, signature count and upload receipts persist in
  localStorage key meridian.matter.v1. Reload restores the current matter demo.
- Production controls and audit persist in meridian.production.v1.
- Reset demo restores baseline matter/control state, closes the document drawer, clears
  generated messages and receipts, and retains audit history (with a reset event).
- Clear local data requires a confirmation click, clears both keys and reloads baseline.
- Corrupted audit checksums block closing readiness. This is a local integrity check,
  not cryptographic authentication or tamper-proof storage.
- If storage is blocked, controls continue in memory for the session.
- window.MeridianDemo.getState() and meridian:state events drive the screens.
- window.MeridianProduction.summary(), ask(q, view), getAudit(), getAnswer(),
  getBenchmark(), verifyAudit() and isClosingReady() expose the local harness for testing.

SCREENSHOTS / CONTACT SHEETS
- meridian-four-screen-contact-sheet.png: Command, Matter Control, Flight Deck, Client Room.
- meridian-production-gaps-contact-sheet.png: four working readiness checks.
- flow-production-*.png: panel states, including client-safe abstention.
- Four clean frames: 1600 × 1000, captured at 2×. ?render=1 hides demo/readiness controls
  while preserving four frames and document interactions; render mode ignores saved state
  and never writes localStorage. Readiness can still be opened programmatically for capture.

BUNDLE
meridian-flow.html
styles.css, styles-cost.css, styles-ux.css, styles-flow.css, styles-document.css, styles-production.css
demo.js, document.js, production.js
benchmark-data.js, benchmark-data.json, benchmark-data.csv, benchmark-summary.json
README-flow.txt
fonts/ (local Inter, IBM Plex Mono and Source Serif 4 files and font-face CSS)

PRODUCTION BOUNDARY
All agreement clauses, parties, source excerpts, signatures, permissions, findings,
benchmarks and budgets are illustrative or synthetic. There is no live iManage connector,
authenticated identity service, real closed-matter cohort, billing feed, client-room delivery,
signature transmission or deployed model. Adapter checks, policy checks, consent records,
answers and the audit chain are local demonstrations. Production deployment requires
authenticated connectors, server-side permissions, durable storage, signed execution
records, evaluation datasets and a live model/retrieval service. No blockchain solution
is included. Desktop prototype only; Safari and mobile layouts have not been tested.
