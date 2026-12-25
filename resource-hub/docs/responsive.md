# Meridian responsive prototype

<!-- guide-refresh-2026-12-24 -->

> **Current implementation guide — reviewed 24 December 2026.** Original research/source dates remain labeled; this refresh updates the prototype response, not the external evidence base. The compact contextual rail is the default; the persistent trust strip's Navigation control expands it without inventing a separate mobile product. The primary mobile tasks are triage, matter identity/deadline/owner, signing blockers, and human review—not exposing every telemetry field at once. Test desktop, tablet and phone with keyboard focus, a request to expand Navigation, collapsed/expanded Client Room history, the sign-off gate, and the evidence comparison. The live Network Solutions acceptance record reports **172/172 checks**, including phone/desktop layouts, navigation/focus, buyer paths and video playback. The earlier 89/93 local responsive result has four checks aimed at the absent standalone `instructional-videos/index.html` viewer; do not present that legacy result as 93/93 passing or as a missing current video hub. The [resource hub](../) is the current nine-master video library. The separate private harness has its own historical acceptance scope, below.

## Current responsive behavior — 24 December 2026

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

The existing 1600 × 1000 desktop stage remains the approved desktop experience. At viewport widths of 900 px or less, the flow switches to a readable, naturally scrolling layout. Four quick destinations (Command, Documents, Review, Client) and an accessible Menu button remain fixed at the bottom. Menu exposes all 13 primary destinations, including Work Inbox and Deadlines, and returns focus after closing. Keyboard focus stays within the menu; Escape closes it. All decisions remain local and synthetic.

## Breakpoints and layout behavior

- **Desktop, above 900 px:** preserve the existing stage scaling, desktop rail and keyboard shortcuts.
- **Tablet, 601–900 px:** stack the main content, use two-column telemetry where it fits, and show a 65dvh document reading area. The header, action bars and modal footers wrap.
- **Phone, up to 600 px:** stack all primary panels, use a 70dvh document reading area, and allow long tables to scroll horizontally inside their containers. Drawers and readiness screens use the viewport with clear 44 px controls and at least 12 px body text. Small native captions remain 11 px minimum.
- **Render mode:** desktop export geometry is intentionally unchanged; `?render=1` never creates mobile-navigation controls or writes state.

## Verification

Use a local static server, never the production FTP account:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Test 390 × 844, 768 × 1024, and 1440 × 900. Exercise the four flow buttons, all 13 menu destinations, overlays, drawer close and Escape, document search/filter and view switching, benchmark modes, and instructional-video playback and caption downloads. Check no page-level horizontal overflow, no failed local asset requests, no browser errors and no unintended persistence in render mode.

The instructional-video library already has fluid 16:9 players, `playsinline`, auto-fit lesson cards, editable SRT/VTT downloads and a phone breakpoint. It is retained unchanged because English captions are burned into all three videos; do not re-add duplicate native caption tracks.

## Hosting

No external service, connector, legal model call or permission grant is added. Source changes are separate from the previously authorized semajhtims.com Meridian upload. The deployment guide and ZIP manifest must be refreshed only after browser checks pass. Saved Webdev routing and auto-publish settings are not changed by this responsive pass.
