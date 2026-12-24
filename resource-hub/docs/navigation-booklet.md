# Meridian primary navigation
## Companion instruction booklet

Meridian has **33 left-rail navigation controls across four screens**. Each is a real button connected to an existing local destination. The same implementation provides mouse activation, keyboard activation, visible focus and matching selection states. There are **13 distinct destinations**; the labels repeat because each screen has its own rail.

Use the application alongside this booklet. Start at Command, then try a screen change, a material drawer, Sources & access, Economics and the Client Room. The prototype is self-contained and uses synthetic matter data.

## Using the controls

| Input | Result |
|---|---|
| Click a rail label | Open its mapped local destination |
| Tab | Move focus to the next available native control on the active screen |
| Enter or Space on a focused rail button | Activate that button and open its destination |
| Escape with a drawer or modal open | Dismiss the overlay without using a rail button |
| Arrow keys outside an input or native control | Advance or return through the four-screen flow |

Tab follows the application's real native focus order. It does not jump to buttons inside a hidden screen. On Command, Tab after Command reaches Matters. On Matter Control, the rail order is Command, Work Inbox, Matters, Documents, Clients, Client Rooms, Flight Deck, Access and Economics. Sources is not one of Matter Control's nine rail labels, although its Sources button on another screen still opens Matter Control's readiness view.

Enter and Space are handled by the browser's native button behavior. The shared controller listens for the resulting `click`; it does not add a second, competing keyboard handler for each button. Keeping button activation and pointer activation on the same path means both inputs run the same destination logic.

When a native control has focus, Meridian does not run its global ArrowLeft, ArrowRight or number-key screen shortcuts. This prevents an arrow key from moving to another screen while you are interacting with a button, link or input. Escape is checked first and still dismisses an open overlay.

## What the 33 controls open

| Label | Destination |
|---|---|
| Command | Command decision queue |
| Work Inbox | Command decision queue |
| Matters | Matter Control workspace |
| Documents | Matter Control workspace |
| Approvals | Board Consent drawer |
| Sources | Sources & access readiness tab |
| Clients | Client Room |
| Client Rooms | Client Room |
| Flight Deck | Flight Deck review workspace |
| Access | Sources & access readiness tab |
| Economics | Matter economics explanation |
| Deadlines | Command decision queue |
| Security | SPM Security Wall drawer |

A drawer or modal is an additional local destination, not a new standalone route. Opening one closes the previous drawer or modal before showing its replacement. The matter's decisions, signatures and readiness records are not changed just by moving between these views.

## How a navigation control is constructed

The old controls were `DIV` elements. They could look clickable while having no keyboard role, focus target or activation behavior. The repaired controls use the browser's native `button` element.

This is the actual Command button in the application:

```html
<button type="button"
  class="nav-item active"
  data-nav="command"
  aria-label="Command — Open the Command decision queue"
  title="Open the Command decision queue">
  <svg class="i"><use href="#i-command"/></svg>
  Command
</button>
```

Each part has a separate purpose. `type="button"` prevents an unintended form-submit interpretation. `data-nav` supplies the stable destination key. `aria-label` describes the control without relying only on its icon. `title` supplies the hover tooltip. The SVG is a decorative icon rather than the accessible name.

The four rails also use:

```html
<aside class="rail" role="navigation" aria-label="Primary navigation">
```

That gives assistive technology four named navigation landmarks instead of a set of unlabeled visual boxes. SVG icons and numeric badge counts are marked decorative inside the navigation buttons. The count remains visible on screen, but the button's accessible label describes its destination rather than reading a decorative badge as part of the name.

## A single destination map

The application does not duplicate a handler inside every button. The markup supplies a key, and `navigation.js` resolves that key through one map. A short excerpt shows three different kinds of destination:

```javascript
var DESTINATIONS = {
  command: { screen: 1, focus: '.command-header h1' },
  'work-inbox': { screen: 1, focus: '.queue' },
  matters: { screen: 2 },
  documents: { screen: 2 },
  approvals: { screen: 2, material: 'board' },
  sources: { screen: 2, readiness: 'sources' },
  'clients': { screen: 4 },
  'client-rooms': { screen: 4 },
  'flight-deck': { screen: 3 },
  access: { screen: 2, readiness: 'sources' },
  economics: { screen: 2, modal: 'cost' },
  deadlines: { screen: 1, focus: '.queue' },
  security: { screen: 2, material: 'spm' }
};
```

`screen` selects the existing four-screen view. `material`, `readiness` and `modal` invoke an existing local document drawer, readiness tab or modal. `focus` optionally identifies the destination content to focus.

One delegated document-level listener resolves the button:

```javascript
document.addEventListener('click', function (event) {
  var item = event.target.closest('.rail .nav-item[data-nav]');
  if (!item) return;
  event.preventDefault();
  event.stopPropagation();
  navigate(item.dataset.nav);
});
```

Using `closest` also resolves a click on the button's icon or text span. The click does not leak into other document interactions. The handler is registered once, not 33 times.

## Active state means a destination, not an action

An active rail state identifies the destination family associated with the current screen. It is not an approval, an upload, a completed check or a second click action.

The groups are defined in `navigation.js`:

```javascript
var ACTIVE_TARGETS = {
  1: ['command', 'matters', 'work-inbox', 'deadlines'],
  2: ['documents', 'approvals', 'sources', 'access', 'economics', 'security'],
  3: ['documents'],
  4: ['clients', 'client-rooms']
};
```

| Current screen | Matching rail labels |
|---|---|
| Command | Command, Matters, Work Inbox, Deadlines |
| Matter Control | Documents, Approvals, Sources, Access, Economics, Security |
| Flight Deck | Documents |
| Client Room | Clients, Client Rooms |

Repeated labels across rails are synchronized from the same map. Some screens can show more than one highlighted label because they offer more than one route into the same destination family. For example, Matters and Documents both lead to Matter Control. Command, Work Inbox and Deadlines all lead to the Command decision queue. Client Room's Clients and Client Rooms both lead to that screen.

The highlighting describes available, related navigation entries. It does not mean that Board Consent, the cost explanation or Sources & access must all be open simultaneously.

### Class and accessibility state

For each matching control, the controller adds `active` and `aria-current="page"`. For every nonmatching control, it removes those markers. The screen-change event triggers the same synchronization when you use the four-step tabs, Next/Previous or arrow shortcuts.

```javascript
var selected = active.indexOf(item.dataset.nav) !== -1;
item.classList.toggle('active', selected);
if (selected) item.setAttribute('aria-current', 'page');
else item.removeAttribute('aria-current');
```

`active` drives the visual treatment. `aria-current="page"` supplies the selection state to assistive technology. The implementation does not use `aria-pressed`, because this is navigation between views, not a toggle button turning something on or off.

The selected styling is deliberately separate from focus and hover. A highlighted destination may or may not currently have keyboard focus. A focused button is not necessarily a selected destination. The browser's brief pressed-button interaction is also separate from the persistent navigation selection.

## Keyboard focus at the destination

Native buttons make the rail focusable, but a screen change can still leave keyboard focus on a control whose screen is no longer visible. Meridian handles that for three destinations: Command, Work Inbox and Deadlines.

Command focuses the Command heading. Work Inbox and Deadlines focus the decision queue. The destination receives `tabindex="-1"`, is focused and is brought into the nearest visible scroll position:

```javascript
target.setAttribute('tabindex', '-1');
target.focus({ preventScroll: true });
target.scrollIntoView({ block: 'nearest' });
```

`tabindex="-1"` allows scripted focus without inserting the content area into the normal Tab sequence. The queue's existing scroll behavior is retained through nearest-block scrolling.

The focus callback verifies that the expected screen is still active. A pending callback from an earlier navigation cannot focus content after you have moved somewhere else. Other destinations do not schedule an explicit destination-focus move.

The browser's focus outline remains visible when a rail button receives keyboard focus. CSS uses `:focus-visible` rather than suppressing outlines for all inputs. This is why a mouse-only appearance and a keyboard-selected control do not require separate, inconsistent controls.

## The visual states in CSS

The button reset removes the browser's default button appearance and makes the control fill the rail width. It also supplies the application's typography, alignment and pointer cursor.

| CSS rule | Visual meaning |
|---|---|
| `.nav-item` | Neutral rail control |
| `.nav-item:hover` | Subtle background and brighter text under the pointer |
| `.nav-item:focus-visible` | Visible cyan outline and brighter text |
| `.nav-item.active` | Selected destination text, background and cyan left edge |
| `.nav-item.active .i` | Cyan icon for the selected destination |

The actual focus and selection rules are:

```css
.nav-item:focus-visible {
  outline: 1px solid var(--cyan);
  outline-offset: -2px;
  color: var(--text);
}
.nav-item.active {
  color: var(--text);
  background: linear-gradient(90deg, rgba(106,220,247,.105), transparent 90%);
  border-left-color: var(--cyan);
}
```

The left-edge border is part of the navigation's launch-control visual language. It makes a selected destination readable without relying on color alone. Hover, focus and selection remain distinct concepts even when their treatments overlap.

## Escape and shortcut boundaries

The global keyboard handler first checks Escape. If a drawer is open, it closes the drawer. Otherwise it closes open modals. Escape does not navigate to another screen.

For non-Escape keys, the handler ignores inputs, textareas, selects, native buttons, links, editable regions and elements with `role="button"`. It also ignores the screen shortcuts while a modal is open. The subsequent shortcut block only runs when those conditions do not apply:

```javascript
if (e.key === 'Escape') {
  if (window.MeridianDocument &&
      window.MeridianDocument.isDrawerOpen()) {
    window.MeridianDocument.closeDrawer();
    return;
  }
  closeModals();
  return;
}
if (e.target.matches('input, textarea, select, button, a, ' +
  '[contenteditable="true"], [role="button"]')) return;
if (document.querySelector('.flow-modal.open')) return;
if (e.key === 'ArrowRight') showScreen(current + 1);
if (e.key === 'ArrowLeft') showScreen(current - 1);
if (['1', '2', '3', '4'].includes(e.key)) showScreen(+e.key);
```

This explains the apparent conflict between two keyboard behaviors. Enter and Space activate the focused button. Arrow keys do not also activate the screen flow while that button has focus. Once focus is outside a native control or editable field, the existing flow shortcuts remain available.

## How the implementation is verified

The dedicated `test_navigation.py` suite checks all 33 controls, all 13 destination mappings, native semantics, accessible names, visible destinations, active groups, unchanged shared state, pointer activation, Enter/Space, Tab focus, destination focus, Escape and focused-control shortcut suppression.

The repaired workspace, an independent clean-checkpoint export and a freshly extracted deployment ZIP each passed **244/244 navigation checks**. Each also passed the original **186/186 browser regression checks**, with no JavaScript errors or failed asset requests. The deterministic `?render=1` test path confirms that navigation does not seed audit writes.

The implementation is divided into three readable pieces:

| File | Responsibility |
|---|---|
| `index.html` | Native rail markup, screen controller, shortcut boundary |
| `navigation.js` | Destination map, delegated activation, selection synchronization, destination focus |
| `styles.css` | Native-button reset, hover, visible focus and selected appearance |

To try another loopback export, set `MERIDIAN_URL` and `MERIDIAN_NAVIGATION_OUTPUT` when running `python3 test_navigation.py`. The default application entry is `/?render=1` on the preview server. Browser checks do not require a database or live model.

The companion evidence is in `NAVIGATION_VERIFICATION_2026-12-17.md` and the `verification/` directory. The [verification report](/home/ubuntu/meridian/NAVIGATION_VERIFICATION_2026-12-17.md) contains the actual test logs and screen captures.

## Local prototype boundary

This is implemented and verified local navigation in desktop Chromium. It is not a new public release. The live hosted deployment still serves its earlier version. Meridian has no authenticated permission backend, live legal-system connector, external signature transmission or real model call. These navigation states do not enforce permissions or establish production readiness.

Automatic publishing remains disabled. The companion booklet explains the application's local controls; it does not authorize a publication or a backend upgrade.
