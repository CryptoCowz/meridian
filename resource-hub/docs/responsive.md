# Meridian responsive prototype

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
