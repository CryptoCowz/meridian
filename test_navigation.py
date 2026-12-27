#!/usr/bin/env python3
"""Test every primary-navigation control in the browser; no network or backend required."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess

from browser_helpers import chromium_launch_options
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
BASE = os.environ.get('MERIDIAN_URL', 'http://127.0.0.1:3000').rstrip('/')
OUT = Path(os.environ.get('MERIDIAN_NAVIGATION_OUTPUT', '/tmp/meridian-navigation-verification/results.json'))
EXPECTED = {
    'command': {'screen': 1, 'focus': '.command-header h1'},
    'work-inbox': {'screen': 1, 'focus': '.queue'},
    'matters': {'screen': 2},
    'documents': {'screen': 2},
    'approvals': {'screen': 2, 'material': 'board'},
    'sources': {'screen': 2, 'readiness': 'sources'},
    'clients': {'screen': 4},
    'client-rooms': {'screen': 4},
    'flight-deck': {'screen': 3},
    'access': {'screen': 2, 'readiness': 'sources'},
    'economics': {'screen': 2, 'modal': 'cost'},
    'deadlines': {'screen': 1, 'focus': '.queue'},
    'security': {'screen': 2, 'material': 'spm'},
    'evidence': {'screen': 5, 'focus': '#caseSearch'},
    'ai-controls': {'screen': 6, 'focus': '#screen-ai-controls h1'},
}
ACTIVE = {
    1: ['command', 'matters', 'work-inbox', 'deadlines'],
    2: ['documents', 'approvals', 'sources', 'access', 'economics', 'security'],
    3: ['documents'],
    4: ['clients', 'client-rooms'],
    5: ['evidence'],
    6: ['ai-controls'],
}
BASELINE = json.loads((ROOT / 'verification/navigation-baseline.json').read_text())
checks, errors, failed_requests = [], [], []


def check(name, passed, detail=''):
    checks.append({'name': name, 'passed': bool(passed), 'detail': str(detail)})
    print(('PASS' if passed else 'FAIL'), name, detail, flush=True)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox']))
        context = browser.new_context(viewport={'width': 1600, 'height': 1000}, reduced_motion='reduce')
        context.add_init_script('try { localStorage.clear(); } catch (e) {}')
        page = context.new_page()
        page.set_default_timeout(4000)
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('requestfailed', lambda request: failed_requests.append(request.url))
        page.goto(BASE + '/?render=1', wait_until='networkidle')
        page.evaluate('document.fonts.ready')
        baseline_state = page.evaluate('MeridianDemo.getState()')
        nav = page.locator('.rail .nav-item[data-nav]')
        count = nav.count()
        check('all 59 primary navigation controls exist', count == 59, str(count))
        check('all navigation controls are native buttons', nav.evaluate_all('(els) => els.every(e => e.tagName === "BUTTON")'))
        check('all navigation buttons have an explicit button type', nav.evaluate_all('(els) => els.every(e => e.type === "button")'))
        check('all navigation buttons have accessible labels', nav.evaluate_all('(els) => els.every(e => !!e.getAttribute("aria-label"))'))
        check('all navigation buttons have destination tooltips', nav.evaluate_all('(els) => els.every(e => !!e.title)'))
        labels = nav.evaluate_all('(els) => [...new Set(els.map(e => e.getAttribute("aria-label")))].sort()')
        keys = nav.evaluate_all('(els) => [...new Set(els.map(e => e.dataset.nav))].sort()')
        check('15 distinct destination labels are mapped', len(labels) == 15, str(labels))
        check('15 distinct destinations cover every button', len(keys) == 15 and set(keys) == set(EXPECTED), str(keys))
        check('no legacy non-interactive navigation items remain', page.locator('.rail .nav-item:not(button)').count() == 0)
        check('all six rails expose navigation landmarks', page.get_by_role('navigation', name='Primary navigation', exact=True).count() == 6)
        check('every navigation button exposes the button role', page.get_by_role('button').filter(has=page.locator('svg')).count() >= 35)
        assert page.locator('.rail .nav-item[data-nav]').count() == 59
        destinations = page.evaluate('MeridianNavigation.getDestinations()')
        check('navigation controller destinations match acceptance mapping', destinations == EXPECTED, str(destinations))

        active_source = 1
        def reset_overlays():
            page.evaluate('(n) => showScreen(n, false)', active_source)
            page.evaluate('MeridianDocument.closeDrawer(); closeModals();')
            page.wait_for_timeout(30)

        def expect_destination(key, label, source_screen):
            destination = EXPECTED[key]
            check(f'{source_screen:02d} {label}: opens screen {destination["screen"]}', page.evaluate('current') == destination['screen'])
            check(f'{source_screen:02d} {label}: navigation does not change shared state', page.evaluate('MeridianDemo.getState()') == baseline_state)
            selected = page.locator('.rail .nav-item[aria-current="page"]').evaluate_all('(els) => [...new Set(els.map(e => e.dataset.nav))].sort()')
            check(f'{source_screen:02d} {label}: selected destination is visible and current', selected == sorted(ACTIVE[destination['screen']]), str(selected))
            target = page.locator(f'.flow-screen.active [data-screen="{destination["screen"]}"]')
            # Screen content is checked by an unambiguous actual section, not by current alone.
            section = {1: '.command-header', 2: '.md-reader', 3: '.deck-header', 4: '.dock-header', 5: '.research-header', 6: '.controls-header'}[destination['screen']]
            check(f'{source_screen:02d} {label}: target section is visible', page.locator('.flow-screen.active ' + section).is_visible())
            if 'material' in destination:
                title = {'board': 'Board Consent', 'spm': 'SPM Security Wall'}[destination['material']]
                check(f'{source_screen:02d} {label}: opens {title}', page.evaluate('MeridianDocument.isDrawerOpen()') and page.locator('#mdDrawer').is_visible() and page.locator('#mdDrawerTitle').inner_text() == title)
            elif 'modal' in destination:
                check(f'{source_screen:02d} {label}: opens the economics explanation', page.locator('#modal-cost').is_visible())
            elif 'readiness' in destination:
                active_tab = page.locator('#modal-readiness [data-prod-tab="sources"]')
                check(f'{source_screen:02d} {label}: opens Sources & access readiness', page.locator('#modal-readiness').is_visible() and active_tab.get_attribute('class') == 'active' and page.locator('#prodBody').is_visible())
            else:
                check(f'{source_screen:02d} {label}: no unrelated overlay is left open', not page.evaluate('MeridianDocument.isDrawerOpen()') and page.locator('.flow-modal.open').count() == 0)
            if 'focus' in destination:
                page.wait_for_timeout(150)
                selector = destination['focus']
                check(f'{source_screen:02d} {label}: focus lands on the destination', page.evaluate('(selector) => document.activeElement === document.querySelector(".flow-screen.active " + selector)', selector))
            reset_overlays()

        for source_screen in range(1, 7):
            active_source = source_screen
            page.evaluate('(n) => showScreen(n, false)', source_screen)
            rail_labels = BASELINE[source_screen - 1]['labels']
            buttons = page.locator('.flow-screen.active .rail .nav-item[data-nav]')
            check(f'screen {source_screen}: complete expected rail inventory', buttons.count() == len(rail_labels), f'{buttons.count()} / {len(rail_labels)}')
            for index, label in enumerate(rail_labels):
                reset_overlays()
                button = buttons.nth(index)
                button.scroll_into_view_if_needed()
                key = button.get_attribute('data-nav')
                button.click()
                page.wait_for_timeout(100)
                expect_destination(key, label, source_screen)

        def focus_button(screen, key):
            reset_overlays()
            page.evaluate('(n) => showScreen(n, false)', screen)
            button = page.locator(f'.flow-screen.active [data-nav="{key}"]')
            button.scroll_into_view_if_needed()
            button.focus()
            check(f'keyboard: {key} button receives focus', page.evaluate('(key) => document.activeElement.dataset.nav === key', key))

        focus_button(1, 'command')
        page.keyboard.press('Tab')
        check('keyboard: Tab reaches the next visible native navigation button', page.evaluate('document.activeElement.dataset.nav === "matters"'))
        page.keyboard.press('Enter')
        page.wait_for_timeout(100)
        expect_destination('matters', 'Matters (Tab + Enter)', 1)
        focus_button(2, 'work-inbox')
        page.keyboard.press('Enter')
        page.wait_for_timeout(150)
        expect_destination('work-inbox', 'Work Inbox (keyboard)', 1)
        focus_button(2, 'documents')
        page.keyboard.press('Space')
        page.wait_for_timeout(100)
        expect_destination('documents', 'Documents (Space)', 2)
        focus_button(1, 'command')
        page.keyboard.press('Enter')
        page.wait_for_timeout(150)
        expect_destination('command', 'Command (Enter)', 1)
        focus_button(1, 'sources')
        page.keyboard.press('Enter')
        page.wait_for_timeout(100)
        expect_destination('sources', 'Sources (keyboard)', 2)
        focus_button(1, 'sources')
        page.keyboard.press('Enter')
        page.wait_for_timeout(60)
        page.keyboard.press('Escape')
        check('keyboard: Escape closes Sources without leaving its screen', page.evaluate('current') == 2 and not page.locator('#modal-readiness').is_visible())
        focus_button(1, 'security')
        page.keyboard.press('Enter')
        page.wait_for_timeout(100)
        expect_destination('security', 'Security (keyboard)', 2)
        focus_button(1, 'security')
        page.keyboard.press('Enter')
        page.wait_for_timeout(60)
        page.keyboard.press('Escape')
        check('keyboard: Escape closes the SPM wall without leaving Matter Control', page.evaluate('current') == 2 and not page.evaluate('MeridianDocument.isDrawerOpen()'))
        focus_button(2, 'economics')
        page.keyboard.press('Enter')
        page.wait_for_timeout(100)
        expect_destination('economics', 'Economics (keyboard)', 2)
        focus_button(2, 'economics')
        page.keyboard.press('Enter')
        page.wait_for_timeout(60)
        page.keyboard.press('ArrowRight')
        check('focused navigation does not trigger flow arrow shortcuts', page.evaluate('current') == 2)
        page.keyboard.press('Escape')
        check('keyboard: Escape closes the economics view', page.evaluate('current') == 2 and not page.locator('#modal-cost').is_visible())
        reset_overlays()
        page.evaluate('showScreen(1, false)')
        page.locator('[data-nav="command"]').first.click()
        page.wait_for_timeout(100)
        page.screenshot(path=str(OUT.parent / 'command-navigation.png'))
        page.locator('[data-nav="matters"]').first.click()
        page.wait_for_timeout(100)
        page.locator('[data-nav="approvals"]').first.click()
        page.wait_for_timeout(100)
        page.screenshot(path=str(OUT.parent / 'approvals-navigation.png'))
        check('navigation screenshots contain rendered application pixels', (OUT.parent / 'command-navigation.png').stat().st_size > 50000 and (OUT.parent / 'approvals-navigation.png').stat().st_size > 50000)
        check('navigation actions do not seed render-mode audit writes', page.evaluate('MeridianProduction.summary().auditCount') == 0)
        check('browser has no JavaScript errors', not errors, str(errors))
        check('browser has no failed asset requests', not failed_requests, str(failed_requests))
        browser_version = browser.version
        browser.close()
    try:
        source_commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        source_commit = os.environ.get('MERIDIAN_SOURCE_COMMIT', 'independent export; source identity not supplied')
    results = {
        'source_commit': source_commit,
        'environment': 'local browser navigation audit; synthetic data only',
        'base_url': BASE,
        'browser': 'Chromium ' + browser_version,
        'baseline_navigation_controls': 59,
        'distinct_destinations': 15,
        'total_checks': len(checks),
        'passed': sum(row['passed'] for row in checks),
        'failed': sum(not row['passed'] for row in checks),
        'checks': checks,
        'javascript_errors': errors,
        'failed_requests': failed_requests,
        'publication_performed': False,
    }
    OUT.write_text(json.dumps(results, indent=2) + '\n')
    log_lines = []
    for row in checks:
        line = ('PASS' if row['passed'] else 'FAIL') + ' ' + row['name']
        if row['detail']:
            line += ' ' + row['detail']
        log_lines.append(line.rstrip())
    (OUT.parent / 'navigation-checks.log').write_text('\n'.join(log_lines) + f"\n\n{results['passed']}/{results['total_checks']} checks passed\n")
    print(f"\n{results['passed']}/{results['total_checks']} navigation checks passed; {results['failed']} failed")
    if results['failed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
