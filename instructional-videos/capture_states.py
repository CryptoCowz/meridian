#!/usr/bin/env python3
"""Capture actual Meridian UI states; never edit product data or product source."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'assets'
OUT.mkdir(exist_ok=True)
URL = 'http://127.0.0.1:3000/?render=1'
TEMPLATE = (ROOT / 'capture.css').read_text()
states = {'source_commit': 'e3f9a9e1d10136e1e5da745959a0be58524cc366', 'synthetic': True, 'videos': []}


def capture(page, video, name, title, subtitle='', focus=None):
    prerequisite = 'PREREQUISITE: APPROVE §7.3 IN MATTER CONTROL → RETURN HERE.' if video == 2 else 'LOCAL PREREQUISITES: VERSION/CONSENT COMPLETE; ANSWERS SOURCE REVIEW COMPLETE FOR 04.' if video == 4 else 'LOCAL PREREQUISITE: VERSION/CONSENT COMPLETE. START WITH A CLEAN LOCAL PROFILE.'
    overlays = '''<header class="lesson"><div class="brand">MERIDIAN <span>/ LOCAL PROTOTYPE</span></div><div class="series">READINESS WALKTHROUGH <b>0%s</b></div></header><div class="prerequisite">%s</div><div class="caption"><div class="eyebrow">%s</div><div class="instruction">%s</div>%s</div>''' % (video, prerequisite, title.upper(), subtitle, '<div class="synthetic">SYNTHETIC MATTER AND COHORT DATA · NO LIVE CONNECTORS</div>')
    page.evaluate('''(o)=>{let root=document.querySelector('#instruction-overlay');if(!root){root=document.createElement('div');root.id='instruction-overlay';document.body.append(root)}root.innerHTML=o.overlay;let style=document.querySelector('#instruction-style');if(!style){style=document.createElement('style');style.id='instruction-style';document.head.append(style)}style.textContent=o.css;document.querySelectorAll('.instruction-focus').forEach(e=>e.classList.remove('instruction-focus'));if(o.focus)document.querySelector(o.focus)?.classList.add('instruction-focus');}''', {'overlay': overlays, 'css': TEMPLATE, 'focus': focus})
    page.wait_for_timeout(250)
    target = OUT / f'v{video}-{len([x for x in states["videos"] if x["video"] == video])+1:02d}-{name}.png'
    page.screenshot(path=str(target), full_page=False)
    state = page.evaluate('({summary:MeridianProduction.summary(),answer:MeridianProduction.getAnswer(),benchmark:MeridianProduction.getBenchmark()})')
    states['videos'].append({'video': video, 'name': name, 'title': title, 'subtitle': subtitle, 'path': str(target), 'state': state})
    print(f'v{video}/{target.name} checks={state["summary"]["checks"]}', flush=True)
    page.evaluate('''()=>{document.querySelector('#instruction-overlay')?.remove();document.querySelector('#instruction-style')?.remove();}''')


def tab(page, name):
    page.locator(f'[data-prod-tab="{name}"]').click()
    page.wait_for_timeout(150)


def action(page, name):
    page.locator(f'[data-prod-action="{name}"]').click()
    page.wait_for_timeout(150)


def versions_pass(page):
    page.evaluate('MeridianDemo.approveIndemnity()')
    tab(page, 'versions')
    action(page, 'align-consent')
    action(page, 'approve-consent')
    action(page, 'restart-signatures')
    action(page, 'restart-signatures')
    for n in range(8):
        page.evaluate('MeridianDemo.uploadSignature()')
    assert page.evaluate('MeridianProduction.versionReady()')


def answers_pass(page):
    tab(page, 'answers')
    action(page, 'run-answer')
    action(page, 'review-answer')
    assert page.evaluate('MeridianProduction.answerReady()')


def ask(page, question):
    page.locator('#prodQuestion').fill(question)
    action(page, 'run-answer')


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--disable-dev-shm-usage'])
    errors = []
    # Each lesson starts with a clean deterministic profile.
    for video in (2, 3, 4):
        ctx = browser.new_context(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1, reduced_motion='reduce')
        page = ctx.new_page()
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.goto(URL, wait_until='networkidle')
        page.evaluate('document.fonts.ready')
        page.evaluate('MeridianProduction.openTab("versions")' if video == 2 else 'MeridianProduction.openTab("answers")' if video == 3 else 'MeridianProduction.openTab("benchmark")')
        if video == 2:
            capture(page, video, 'conflicts', '02 · Version and consent', 'The board reference and signing set start behind the staged amendment.', '[data-prod-tab="versions"]')
            page.keyboard.press('Escape')
            page.evaluate('showScreen(2, false)')
            page.wait_for_timeout(150)
            page.locator('.md-outline-item[data-clause="7.3"]').click()
            page.locator('.md-primary-action').click()
            capture(page, video, 'clause', 'Approve §7.3 in the document', 'The agreement is the decision surface. This local approval stages v13; it does not rewrite the v12 body.')
            page.evaluate('MeridianProduction.openTab("versions")')
            capture(page, video, 'alignment', 'Execution-set mapping', 'v11 is the old board reference. v12 is the current body. v13 stages the 3× cap.')
            capture(page, video, 'stage', 'Stage the approved change', 'Approving §7.3 stages v13. It does not rewrite the v12 body.')
            action(page, 'align-consent')
            capture(page, video, 'aligned', 'Align the board record', 'Alignment updates BC-003 to v13. Board approval is still required.')
            action(page, 'approve-consent')
            capture(page, video, 'approved', 'Record board approval', 'Consent approval is local. The signature set is still stale.')
            action(page, 'restart-signatures')
            capture(page, video, 'confirm', 'Confirm the new signing set', 'A second click is required. Prior local signature pages will be superseded.')
            action(page, 'restart-signatures')
            capture(page, video, 'reset', 'Eight fresh v13 uploads', 'The counter resets to zero. Upload new pages; do not reuse the old set.')
            page.evaluate('MeridianDemo.uploadSignature()')
            for n in range(7):
                page.evaluate('MeridianDemo.uploadSignature()')
            assert page.evaluate('MeridianProduction.versionReady()')
            capture(page, video, 'verified', 'Version and consent verified', 'All eight pages belong to v13. No conflict remains in the local execution set.')
        elif video == 3:
            versions_pass(page)
            tab(page, 'answers')
            capture(page, video, 'questions', '03 · Validated answers', 'Choose an example or enter a question. Retrieval is a local deterministic evaluator.')
            action(page, 'run-answer')
            capture(page, video, 'supported', 'A supported local answer', 'Three synthetic sources checked. Three valid. No unsupported claims.', '.prod-answer')
            page.locator('[data-prod-action="inspect-source"][data-source-id="S3"]').click()
            page.wait_for_timeout(150)
            capture(page, video, 'citation', 'A citation calls its material', 'S3 opens the economics material as local context. Production needs an exact authorized evidence excerpt.')
            page.keyboard.press('Escape')
            page.evaluate('MeridianProduction.openTab("answers")')
            ask(page, 'What is the regulatory outside date?')
            capture(page, video, 'missing', 'Incomplete evidence: abstain', 'The linked §9.1 excerpt has no outside date. Absence here does not prove absence elsewhere.')
            ask(page, 'What is the certified color of the lunar launch pad?')
            capture(page, video, 'unknown', 'Unknown question: abstain', 'NO_VALIDATED_SOURCE. Meridian does not invent a legal conclusion.')
            ask(page, 'Does the playbook allow uncapped liability?')
            page.evaluate('MeridianProduction.ask("Does the playbook allow uncapped liability?", "client")')
            capture(page, video, 'client', 'Client-safe evidence boundary', 'The local client request returns NO_CLIENT_SOURCE. Client visibility must be authorized, not inferred from a UI role.')
            ask(page, 'Does the playbook allow uncapped data-breach liability?')
            action(page, 'review-answer')
            assert page.evaluate('MeridianProduction.answerReady()')
            capture(page, video, 'verified', 'Human source review recorded', 'A local reviewed answer completes gap 03. Production needs authenticated retrieval and claim-level validation.')
        else:
            versions_pass(page)
            answers_pass(page)
            tab(page, 'benchmark')
            capture(page, video, 'cohort', '04 · Benchmark uncertainty', 'Default: New York, Series B financing, SPA, $250K–$750K, closed matters, no 1.5× IQR outliers.')
            action(page, 'run-benchmark')
            capture(page, video, 'results', 'Intervals, not certainty', 'Median $455K · 95% interval $401K–$497K. Forecast $512K: P83 · P65–P96. Forecast $498K: P70 · P52–P87.', '.prod-bench-stats')
            page.locator('details summary').click()
            page.wait_for_timeout(100)
            capture(page, video, 'audit', 'Inspect cohort decisions', '32 synthetic records → 24 matched. Excluded: 3 open, 2 outliers, 5 outside match. Small samples and selection bias remain.')
            page.locator('[data-prod-mode="outliers"]').click()
            action(page, 'run-benchmark')
            capture(page, video, 'changed', 'Changing the cohort resets review', 'Include outliers produces n=26. The prior uncertainty review is no longer valid.')
            page.locator('[data-prod-mode="default"]').click()
            action(page, 'run-benchmark')
            capture(page, video, 'returned', 'Return to the default cohort', 'The previous outlier-mode review remains invalid. Review the current default result.')
            action(page, 'review-benchmark')
            assert page.evaluate('MeridianProduction.benchmarkReady()')
            capture(page, video, 'verified', 'Record uncertainty review', 'The 3,000-draw bootstrap is synthetic calibration, not market data or a guarantee of fees.')
        ctx.close()
    browser.close()
    assert not errors, errors
    states['errors'] = errors
    (ROOT / 'states.json').write_text(json.dumps(states, indent=2) + '\n')
    print(f'Captured {len(states["videos"])} real UI states with no JavaScript errors.', flush=True)
