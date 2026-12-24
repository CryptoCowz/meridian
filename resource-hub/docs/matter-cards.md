# Mobile matter cards — Matter identity + Deadline/owner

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
