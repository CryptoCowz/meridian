# Meridian primary navigation

> **Current instruction booklet — 24 December 2026.** This booklet describes the current six-screen navigation implementation: 59 native controls across 15 destinations, compact contextual rails expanded through the persistent trust strip's Navigation control, and matching pointer/keyboard selection states. Native button activation is delegated to one destination map; screen-change events synchronize active state, and explicit destination-focus moves verify the intended screen remains active. Escape dismisses overlays before any shortcut. The older four-screen controls below have been replaced by this current map; historical 33-control counts are not current operating instructions. Use the current start-here walkthrough and live resource hub for supporting material.

<!-- guide-refresh-2026-12-24 -->

<!-- guide-refresh-navigation-map -->

## Current navigation booklet — 24 December 2026

## Current control map — 24 December 2026

Meridian has **59 native left-rail controls across 15 distinct destinations** in the current six-screen build. The labels repeat across contextual rails; the persistent trust strip's Navigation button expands the compact default rail. The current controls use native buttons, visible focus, keyboard activation and delegated click handling. The original 33-control/13-destination booklet is superseded, not silently relabeled.

| Label | Destination |
|---|---|
| Command | Command decision queue |
| Work Inbox | Command decision queue |
| Matters | Matter Control workspace |
| Documents | Matter Control workspace |
| Approvals | Board Consent material drawer |
| Sources | Sources & access readiness |
| Access | Sources & access readiness |
| Clients | Client Room |
| Client Rooms | Client Room |
| Flight Deck | Flight Deck review/sign-off workspace |
| Economics | Matter economics explanation modal |
| Deadlines | Command decision queue |
| Security | SPM Security Wall drawer |
| Evidence | Evidence Library search |
| AI Controls | AI & Firm Controls |

| Input | Current result |
|---|---|
| Click a rail button | Open its mapped local destination |
| Tab | Move through available native controls on the active screen |
| Enter / Space on a rail button | Activate it using native button behavior |
| Escape | Dismiss an open drawer/modal before any other shortcut |
| Arrow Left / Right | Change screen only outside inputs, native controls and open modals |
| Phone Navigation control | Expand the compact contextual rail |

## Focus and active-state behavior

Tab does not enter hidden screens. Enter/Space share the same delegated activation path as pointer clicks. When a destination such as Command, Work Inbox or Deadlines specifies a focus target, the controller checks that the intended screen remains active before moving focus. `tabindex="-1"` allows programmatic destination focus without adding the container to normal Tab order. CSS keeps hover, keyboard focus and selected destination styling distinct.

The active mapping associates Command/Matters/Work Inbox/Deadlines with Command; Documents/Approvals/Sources/Access/Economics/Security with Matter Control; Documents with Flight Deck; Clients/Client Rooms with Client Room; Evidence with Evidence Library; and AI Controls with AI & Firm Controls. Multiple highlighted labels mean related navigation destinations, not multiple approvals or simultaneous documents. State is synchronized by screen-change events; moving between destinations does not alter signatures, review or readiness records.

## Verification and boundaries

The navigation acceptance suite covers native controls, accessible names, activation, active state, destination focus, Escape and shortcut suppression. The latest local/live verification context includes **390/390 navigation checks**, with **172/172 Network Solutions release checks** separately covering live guide bytes, buyer paths, responsive layouts, sign-off gating and actual video playback. These are synthetic acceptance records, not authenticated tenant or legal-release certification.

Use the application alongside this booklet. No new standalone route, legal-system connector, external signature transmission, real model call, permission backend or production authorization is introduced by these controls. The legacy standalone instructional-videos viewer is absent; the [resource hub](../) hosts the nine current video masters.
