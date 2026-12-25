# Mobile matter cards — Matter identity + Deadline/owner

<!-- guide-refresh-2026-12-24 -->

> **Current implementation guide — reviewed 24 December 2026.** Original research/source dates remain labeled; this refresh updates the prototype response, not the external evidence base. Matter cards now sit within the six-screen flow: Command triage, Matter Control identity/readiness/economics, Flight Deck review and exceptions, Client Room external readiness, Evidence Library comparison, and AI & Firm Controls policy. On narrow screens, identify the matter and deadline/owner before the evidence details rather than presenting a compressed six-column table. Client Room's current signing/upload blockers stay above the scroll area; its activity history is collapsed. The economics fixture remains local. Use this behavior guide alongside the current start-here walkthrough, not as a separate four-screen product description.

## Current matter-card presentation — 24 December 2026

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

This change implements sections **#2 Matter identity** and **#3 Deadline/owner** of the proposed mobile matter-card design in the Meridian prototype available in this workspace. The recorded localhost Command screen is a newer project that is not present in the sandbox; this release does not claim to have edited that separate localhost copy.

## Behavior

At **600px and below**, each of the six Matter Constellation rows becomes a touch-friendly card. The first view shows the matter title, separate matter reference and client/organization, stage/status, next external event with its source, accountable owner and source coverage. At 601px and above, the approved six-column desktop table remains intact. A tablet still uses the readable table, avoiding a compressed six-column phone layout.

The entire card opens Matter Control by pointer, **Enter or Space**. Each card has a descriptive accessible label including its identity, client, stage, status, next external event and owner. Avatars are decorative because the full owner name is present. Cards have at least a 44px effective touch target and visible keyboard focus. No backend, connector, storage write or external publishing is introduced.

## Files

| File | Purpose |
|---|---|
| `styles-matter-cards.css` | Mobile card layout, readable typography, identity hierarchy, deadline/owner blocks, focus and responsive gutter adjustments. |
| `matter-cards.js` | Local-only keyboard navigation and descriptive ARIA labels. Reuses existing `data-goto` behavior. |
| `index.html` | Sandbox prototype backup/reference with the matter-table markup and asset registrations. Do not paste this whole file over the newer Command project. |
| `index-snippet.html` | Six-row reference markup to adapt to the newer project. |
| `test_matter_cards.py` | Focused five-viewport acceptance and keyboard tests. |

Load the CSS after the existing responsive CSS and the script before the closing body element:

```html
<link rel="stylesheet" href="styles-matter-cards.css">
<script src="matter-cards.js"></script>
```

The CSS currently scopes the portfolio to `.command-left .matter-table`, matching the sandbox layout. In a new shell, retain `.matter-table`, `.matter-row`, `.matter-name`, `.matter-title`, `.matter-reference`, `.matter-client`, `.matter-phase`, `.matter-next strong`, `.matter-owner-name` and `.proof-mini`, or adapt that scope selector to the new wrapper. Do not invent client names or deadlines: map the classes to the existing matter fields. Keep desktop table markup unchanged.

## Verification

The focused suite passed **261/261 checks** at **320, 390, 600, 768 and 1440px**. It covers six cards per responsive view, separate identity fields, descriptive labels, card targets, readable title/deadline type, no horizontal overflow and keyboard activation. The existing navigation suite passed **244/244** checks. The existing broader responsive suite passed **92/93**: the single failure concerns playback of an existing instructional-video lesson, not these matter cards. That unrelated video library was not regenerated or modified.

All matter data is synthetic. No live iManage connection, production security certification, public website change, publishing-route change or connector change was made. The existing public site and saved publishing configuration remain untouched.
