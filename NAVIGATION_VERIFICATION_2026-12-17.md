# Meridian navigation repair: 244 checks passed

Every left-rail control now opens an existing part of Meridian. The repaired workspace and an independent clean-checkpoint staging export each passed **244/244 navigation checks** with no JavaScript errors or failed asset requests. Both also passed the original **186/186 browser regression checks**. The refreshed 37-file staging export passed **450/450 route checks**.

This verifies the local prototype in desktop Chromium, not a new public release. No publication was performed. The existing hosted deployment continues to serve its earlier release.

## The problem and the repair

The baseline contained 33 left-rail controls: 8 in Command, 9 in Matter Control, 8 in Flight Deck and 8 in Client Room. All 33 were `DIV` elements with no click handler. They looked like navigation, but clicking them did nothing and they could not receive keyboard focus.

All 33 occurrences are now native buttons with an explicit button type, destination label and tooltip. Four rails expose a named navigation landmark. Shared `navigation.js` maps the 13 distinct labels to real local destinations. The labels repeat across screens; 33 controls is the correct inventory, not 34.

The controller closes a previous overlay before opening its destination, updates matching rail selections and `aria-current`, and synchronizes selections when the four-step controller changes screens. It does not change the matter decision state, approve a decision, upload signatures or write audit entries. Stale destination-focus callbacks cannot move focus after a newer screen navigation.

## Where the controls go

| Label | Local destination |
|---|---|
| Command | Screen 1 decision queue; focus on the command heading |
| Work Inbox | Screen 1 decision queue |
| Matters | Screen 2 document-first Matter Control |
| Documents | Screen 2 Matter Control |
| Approvals | Screen 2 Board Consent material drawer |
| Sources | Screen 2 readiness Sources & access tab |
| Clients | Screen 4 Client Room |
| Client Rooms | Screen 4 Client Room |
| Flight Deck | Screen 3 review workspace |
| Access | Screen 2 readiness Sources & access tab |
| Economics | Screen 2 cost explanation |
| Deadlines | Screen 1 deadline-ranked decision queue |
| Security | Screen 2 SPM Security Wall material drawer |

These destinations reuse the existing screens, drawers, readiness controls and economics explanation. They are not new legal-service integrations.

## Checks performed

The dedicated suite checks all 33 controls, native semantics, accessible labels, all 13 destination mappings, every pointer-activated control on each screen, visible target sections, correct overlays, selected destinations, unchanged shared state, Enter/Space activation, Tab focus, destination focus, Escape dismissal, and focused-button shortcut suppression.

The deterministic browser entry path is `/?render=1`. The suite confirms that the actions do not seed render-mode audit writes. It also checks for browser errors and failed requests.

The route suite exercises all 37 exported files through GET and HEAD, verifies body identity and MIME types, checks initial HTML/CSS/font/navigation dependencies, and rejects missing routes rather than accepting the application fallback. These are isolated loopback-staging results, not checks of the hosted platform's matcher, caching or generated sitemap/robots.

## Saved evidence

The independent export was rebuilt from saved checkpoint `2b1b3058e0aa0a03956c22fce18e35e38f9e9110` using `python3 build_static.py`. All 37 file bodies matched the reviewed workspace export. The content-list identity is recorded in `verification/export-identity.json`.

- `verification/navigation-workspace-results.json`: all 244 workspace checks.
- `verification/navigation-staging-results.json`: all 244 independent-export checks.
- `verification/navigation-workspace-checks.log`: readable workspace check log.
- `verification/navigation-staging-checks.log`: readable staging check log.
- `verification/navigation-workspace-regression-186.log`: original workspace regression.
- `verification/staging-regression-186.log`: original independent-export regression.
- `verification/navigation-staging-route-results.json`: 450 route checks.
- `verification/navigation-baseline.json`: ordered pre-repair rail inventory and no-op baseline.
- `verification/command-navigation.png`: actual repaired Command screen.
- `verification/approvals-navigation.png`: actual Board Consent navigation destination.

To reproduce the dedicated navigation suite, start the preview and run `python3 test_navigation.py`. To run it against another loopback export, set `MERIDIAN_URL` to that origin and `MERIDIAN_NAVIGATION_OUTPUT` to the result path. Outside a Git working tree, supply `MERIDIAN_SOURCE_COMMIT` for the evidence metadata; browser tests do not depend on Git.

## What remains outside this build

Meridian remains a synthetic local prototype. There is no authenticated backend, live permission service, real model call, external signature transmission or durable signed evidence store. Desktop Chromium at 1600 × 1000 is the tested surface. Mobile, Safari and production performance are not validated.

The existing strict-static routing configuration remains saved as `/*` to `static`, without SPA fallback. Automatic publishing remains disabled. Hosted response checks and any public-release verification require a separately authorized publication.
