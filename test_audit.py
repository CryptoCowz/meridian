#!/usr/bin/env python3
"""Gemini audit regression checks against the exported static Meridian build."""
from __future__ import annotations
import json, os, re
from pathlib import Path
from browser_helpers import chromium_launch_options
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
BASE = os.environ.get('MERIDIAN_URL', 'http://127.0.0.1:3002').rstrip('/')
OUT = ROOT / 'verification/audit-regressions.json'
checks = []
def check(name, condition, detail=''):
    checks.append({'name': name, 'passed': bool(condition), 'detail': str(detail)})

with sync_playwright() as p:
    browser = p.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox']))
    page = browser.new_page(viewport={'width': 1440, 'height': 960}, device_scale_factor=1)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(BASE + '/', wait_until='networkidle')
    check('single persistent trust strip', page.locator('.workspace-trust').count() == 1)
    check('single buyer entry from prototype', page.locator('.workspace-trust a[href="pilot.html"]').is_visible())
    check('compact primary rail is expanded by request', page.locator('.workspace-rail-toggle').get_attribute('aria-expanded') == 'false')
    page.locator('.workspace-rail-toggle').click()
    check('rail toggle exposes expanded state', page.locator('.workspace-rail-toggle').get_attribute('aria-expanded') == 'true')
    check('primary navigation remains accessible after expanding', page.locator('#commandRail .nav-item').count() == 10)
    check('all rail label text collapses with the navigation icons', page.locator('#commandRail .nav-item').evaluate_all('(els)=>els.every((e)=>[...e.childNodes].every((n)=>n.nodeType!==Node.TEXT_NODE || !n.textContent.trim()))'))
    check('partner focus replaces telemetry panel', page.locator('.partner-brief').is_visible() and page.locator('#screen-command .telemetry-panel').count() == 0)
    page.locator('[data-audit-action="sources"]').first.click()
    check('source health opens on demand', page.locator('#modal-sources.open').count() == 1)
    page.keyboard.press('Escape')
    check('source drawer restores focus to opener', page.locator('[data-audit-action="sources"]').first.evaluate('el => el === document.activeElement'))
    page.locator('[data-audit-action="pilot"]').first.click()
    check('pilot brief opens as accessible dialog', page.locator('#modal-pilot.open').count() == 1)
    check('buyer brief is portable', page.locator('#modal-pilot a[href="pilot.html"]').count() == 1)
    check('buyer brief has honest no-certification boundary', 'No SOC 2 certification' in page.locator('#modal-pilot').inner_text())
    check('buyer brief has proposed read-only Week 1', 'Read-only discovery' in page.locator('#modal-pilot').inner_text())
    page.keyboard.press('Escape')
    page.locator('[data-step="2"]').click()
    check('outline ends in rendered excerpt p12', page.locator('.md-outline-item b').all_text_contents()[-1] == 'p.12')
    check('rendered excerpt footer is not page42of42', 'EXCERPT P.12 OF 42' in page.locator('#mdReader').inner_text())
    check('immutable body and staged amendment explained', 'v12' in page.locator('#screen-mission-control .statusbar').inner_text() and 'v13 STAGED' in page.locator('#screen-mission-control .statusbar').inner_text())
    check('redlines have non-color labels', page.locator('.md-redline-added[data-change="+ ADDED"]').count() > 0 and page.locator('.md-redline-removed[data-change="− REMOVED"]').count() > 0)
    page.locator('[data-step="3"]').click()
    check('flight deck is sign-off not clause drafting', page.locator('.audit-signoff').is_visible())
    check('flight-deck findings use excerpt pagination', 'P.8' in page.locator('.review-panel').inner_text() and 'P.10' in page.locator('.review-panel').inner_text() and 'P.12' in page.locator('.review-panel').inner_text())
    check('sign-off gate advertises missing review', page.locator('#fdApprove').get_attribute('aria-disabled') == 'true')
    before = page.locator('.flow-screen.active').get_attribute('data-screen')
    page.locator('#fdApprove').dispatch_event('click')
    check('gated sign-off does not advance screen', page.locator('.flow-screen.active').get_attribute('data-screen') == before)
    page.locator('[data-step="4"]').click()
    check('client signing readiness above history', page.locator('.client-priorities').is_visible())
    check('client upload action is above fold', page.locator('.client-priorities [data-audit-action="upload"]').bounding_box()['y'] < 900)
    check('detailed client history starts collapsed', page.locator('.client-history').evaluate('(el) => !el.open'))
    check('client footer date window coherent', '09–18 DEC 2026' in page.locator('#screen-docking .statusbar').inner_text())
    page.locator('[data-step="5"]').click()
    check('evidence links to concrete clause workflow', page.locator('.evidence-workflow').is_visible())
    page.locator('[data-audit-action="compare"]').first.click()
    check('public precedent comparison filters without modifying Atlas', page.locator('#caseType').input_value() == 'AI verification' and page.locator('#caseCount').inner_text().startswith('1 PUBLIC RECORDS'))
    page.locator('[data-step="6"]').click()
    check('AI matrix has ownership, egress and human gate', page.locator('.boundary-matrix dl > div').count() == 3)
    check('AI matrix owns server-side keys', 'server-held credentials' in page.locator('.boundary-matrix').inner_text())
    check('AI matrix states no synthetic egress', 'Nothing in this prototype' in page.locator('.boundary-matrix').inner_text())
    check('full AI policy controls remain available', page.locator('.controls-grid').is_visible())
    check('no future staged timestamp', '09:44' not in page.locator('body').inner_text())
    check('readiness total says UNRUN, not failed', 'UNRUN · 0 / 4 LOCAL CHECKS' in page.locator('#prodChecks').text_content())
    pilot = browser.new_page(viewport={'width': 390, 'height': 844})
    pilot.goto(BASE + '/pilot.html', wait_until='networkidle')
    check('portable pilot page resolves', pilot.locator('h1').is_visible())
    check('pilot page explains DMS overlay not replacement', 'replace the DMS' in pilot.locator('body').inner_text())
    check('pilot page procurement architecture brief exists', pilot.locator('#architecture').is_visible())
    check('pilot page security claims explicitly bounded', 'does not claim SOC 2' in pilot.locator('body').inner_text())
    check('pilot page no fabricated price', 'No published price' in pilot.locator('body').inner_text())
    pilot.locator('a[href="resources/files/read/deployment.html"]').click()
    pilot.wait_for_load_state('networkidle')
    check('phone pilot links portable architecture reader', 'Production' in pilot.locator('body').inner_text() or pilot.locator('article').count() > 0)
    check('browser has no JavaScript errors', not errors, errors)
    for path, label in [('desktop', {'width': 1440, 'height': 960}), ('phone', {'width': 390, 'height': 844})]:
        shot = browser.new_page(viewport=label)
        shot.goto(BASE + '/', wait_until='networkidle')
        shot.screenshot(path=str(ROOT / f'verification/audit-{path}.png'), full_page=True)
        shot.close()
    browser.close()

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps({'total_checks':len(checks),'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks),'base_url':BASE,'checks':checks},indent=2)+'\n')
for c in checks:
    if not c['passed']:
        print('FAIL', c['name'], c['detail'])
print(f"{sum(c['passed'] for c in checks)}/{len(checks)} audit checks passed")
raise SystemExit(0 if all(c['passed'] for c in checks) else 1)
