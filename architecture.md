# Meridian prototype architecture

## Runtime

Serve the verified standalone HTML/JavaScript application with Python's standard-library HTTP server on port 3000. Use no database, model API, authentication service, live legal-system connector or external runtime dependencies. The server only provides static assets and the route manifest; all application decisions are local synthetic demonstrations.

The entry point is `index.html`, a functional port of the verified `meridian-flow.html`. Keep the existing readable `demo.js`, `document.js`, `production.js`, benchmark datasets, fonts and CSS. `navigation.js` is the shared primary-navigation controller. Keep `test-final.py`, `test_navigation.py` and `build_benchmark.py` as the regression and reproducibility utilities.

## Primary navigation

All six left rails use native buttons with explicit destination labels and a shared `navigation.js` controller. Command, Work Inbox and Deadlines open the decision queue; Matters and Documents open the Atlas workspace; Approvals opens Board Consent; Clients and Client Rooms open the client-safe screen; Flight Deck opens review; Security opens the SPM wall; Economics opens the cost explanation. Sources and Access open the existing local readiness Sources & access tab. Evidence opens screen 5 and focuses the public-case search; AI Controls opens screen 6 and focuses its heading. Expanded screens reuse the original rail markup with a cloned navigation landmark, not duplicate destination logic. These are reachable existing local views, not new provider integrations or permission services.

Buttons support pointer and Enter/Space activation, visible keyboard focus and matching screen selection. Navigation emits a local screen-change event; flow arrow shortcuts do not override focused native controls. Opening a destination closes previous modal/drawer overlays. No navigation action seeds audit writes, changes the matter baseline or performs an external write.

## Evidence and firm-owned AI expansion

`public-case-data.js` contains four attributed public opinions and three public guidance documents. `extension.js` renders the research library, filters and reader; `styles-expansion.css` supplies the existing launch-style layout. Public case summaries and proposed evidence safeguards are research aids, not legal advice. Evidence selection does not change Atlas. Official-source links are outbound navigation, not live connectors. Research notes live in `research/2026-12-24/`; `07-ux-audit-actions.md` records the complaint-to-action disposition and source limits.

The AI Controls screen simulates an enterprise workspace and firm policy, not authentication or a model API. A saved demo policy, simulated client-use approval and mandatory named human review gate an allowlisted local preview. Changing policy, consent, provider or task invalidates a draft review. The reviewer action writes one small `sessionStorage` record (`meridian-demo-review`) in the current tab only; it does not change the existing matter/control stores and is neither durable evidence nor a signed approval. No credential fields exist. “Not used for training” is distinguished from “zero data retention.” `modal-guardrails.js` supplies shared modal focus handling, restoration and visible keyboard focus for both old and new overlays.

## Serving and delivery

- Serve `/` and the six in-page screens through one HTML entry; keep navigation in the existing client-side state.
- Serve `public/manus-routes.json` at `/manus-routes.json` with HTTP 200 JSON.
- Serve `/health` with HTTP 200 in the development preview server only. It is not exported or part of the published website; the strict static host returns 404 for that missing route.
- Use relative asset URLs and locally bundled fonts; do not build URLs from the proxy host.
- Do not add X-Frame-Options or restrictive frame-ancestors headers.
- Declare the static publish build as `python3 build_static.py` with output `dist/`; use `python3 server.py` for the managed preview command. The hosted build copies committed browser files and does not install runtime dependencies.
- Configure the published catch-all as `/*` → `static` without `spaFallback`. Unknown routes must return 404 rather than the application document. The static platform contract supplies an empty error body, not a styled 404 page; no server capability or production backend is enabled by this change. Verify root and representative asset paths after the routing policy is published.
- Keep automatic publishing disabled. Agent work saves checkpoints; owner-controlled publication and visibility changes remain separate. A public deployment serves an earlier checkpoint until a new release is published.

## Data and security boundaries

The existing demo uses localStorage keys `meridian.matter.v1` and `meridian.production.v1`. These are local user-controlled demo stores, not durable production evidence. `?render=1` ignores persisted state and suppresses writes while retaining document interactions.

The six adapters, three boundary tests, source excerpts, signatures, board approval, messages, answer templates, checksummed audit and cohort statistics are local fixtures or synthetic data. Preserve these boundaries in the interface and README. Do not relabel fixture permissions as server-side authorization or citation drawer navigation as canonical evidence resolution.

The application has no server permission enforcement, live source retrieval, external signatures, real model calls, real market fees or signed WORM receipts. The citation/access specification remains a proposal, not a backend implemented by this prototype.

## Existing design direction

Keep the approved near-black launch-control interface, restrained cyan/amber/green telemetry, thin rules, document-first paper center, readable serif agreement typography and locally bundled Inter / IBM Plex Mono / Source Serif 4. Preserve the calm three-zone structure: matter state left, document/work in the center and exceptions/inspection right. Do not add decorative starfields, animations or generic hero imagery.

- **Design movement:** Operational telemetry translated into readable legal-document control; derived from SpaceX broadcast interfaces, not a visual clone.
- **Core principles:** State before documents; consequence before chronology; explain why; the same truth through internal and client-safe lenses.
- **Color philosophy:** Near-black reduces operational noise; cyan is navigation, green/amber express a named economic state, blue means HOLD, red means true denial/NO-GO.
- **Layout paradigm:** Fixed thin-header workspace with a document body, source outline and contextual inspector; four in-page stages share state rather than isolated dashboard cards.
- **Signature elements:** Telemetry header, the upper-right economics capsule, and a clause-linked material drawer with back navigation.
- **Interaction philosophy:** Human approval and explicit state changes; no autonomous external action or hidden data writes.
- **Animation:** Existing restrained 120–180ms state transitions only. Honor the existing render mode and preserve the calm default.
- **Typography:** Inter for interface labels, IBM Plex Mono for telemetry/receipts, Source Serif 4 for the agreement. Keep paper readable and status text paired with color.
- **Brand essence:** A calm matter-operations layer for legal teams that already use a DMS. Precise, candid and attentive.
- **Brand voice:** Operational and specific: “Core decisions complete; production controls block GO.” / “Synthetic cohort · not measured market fees.”
- **Wordmark/logo:** MERIDIAN, with a compact vertical-rule/horizontal-tick mark; existing cyan is the signature color.
- **Signature brand color:** `#6ADCF7`.

## Persistent project checks

Retain the original 186-check Playwright regression suite and the dedicated primary-navigation suite. Run both against the workspace copy and an independent static export after packaging. The navigation repair passed 244/244 checks on both; the original 186 checks also passed on both. Verify assets, route manifest, HTTP readiness and diagnostics before delivery. The current four-screen flow is tested in desktop Chromium; mobile/Safari and production performance are not validated.

`verify_staging_routes.py` checks an isolated strict-static export and loopback server without changing runtime features. It tests every exported file, GET/HEAD, MIME/body identity, HTML/CSS/font dependencies, missing routes, crawler agents, query handling, unsupported methods and traversal safety. Encoded dot segments may normalize to a safe export-owned file; the suite accepts those only when the response is one of the known exported bodies. A staging pass verifies the static files and expected 404 contract, not hosted route matching, platform-generated SEO documents, cache headers or CDN enrichment. Those remain release checks after explicit publication.

`package_web_deployment.py` rebuilds `git archive HEAD` in a temporary checkout using the stored build command, verifies its browser files match the reviewed workspace export, and writes a deterministic root-level ZIP. The adjacent guide, checksum and package manifest are deployment handoff files, not browser routes or files uploaded to the public website root. Packaging does not modify configuration or publish. A different deployment domain needs matching canonical/Open Graph URL updates; the existing archive targets the confirmed Manus origin.

The inventory extends the existing 33 navigation buttons and 13 destinations to 35 buttons and 15 destinations across six screens. Existing suites should retain their four-screen cases; new expansion tests assert evidence filtering/source identity, research-state isolation, policy-consent gating, stale-review invalidation and zero external AI calls. The prior numeric test totals are historical, not the acceptance count of this expanded build.

## Audit-driven refinements

`audit.js` and `styles-audit.css` are presentation/controller refinements loaded after the original scripts. They do not create a second router or state model: they reuse `showScreen`, `openModal`, the shared readiness controller and the existing document/material APIs. The audit controller supplies an accessible expandable contextual rail, a single synthetic-workspace trust strip, partner-first Command, a clear Flight Deck sign-off queue, Client Room readiness-first layout and the AI boundary matrix. Advanced controls remain available and native-button navigation remains unchanged.

`SPA v12` is the immutable current document; the rendered 42-page source uses excerpt locators 1–12. The v13 proposal is a separate amendment history, never the current source body. Dates use the 9 December snapshot and 18 December external closing/access deadline. Readiness labels distinguish unrun from completed checks. `/pilot.html` is a separate portable static buyer page using relative navigation and no client records or external runtime dependencies. It presents a proposed read-only pilot and evaluation plan, not an implemented connector, security certification or fabricated commercial return.
