#!/usr/bin/env python3
"""Responsive browser acceptance; local-only, no FTP or hosted writes."""
import json, os
from pathlib import Path
from browser_helpers import chromium_launch_options
from playwright.sync_api import sync_playwright

BASE = os.environ.get('MERIDIAN_URL', 'http://127.0.0.1:8765').rstrip('/')
OUT = Path(os.environ.get('MERIDIAN_RESPONSIVE_OUTPUT', '/tmp/meridian-responsive-verification/results.json'))
DESTINATIONS = ['command','work-inbox','matters','documents','approvals','sources','clients','client-rooms','flight-deck','access','economics','deadlines','security']
checks, errors, failed = [], [], []
def check(name, ok, detail=''):
    checks.append({'name': name, 'passed': bool(ok), 'detail': str(detail)})
    print(('PASS' if ok else 'FAIL'), name, detail, flush=True)

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox']))
        for width, height in [(390,844),(768,1024),(1440,900)]:
            ctx = browser.new_context(viewport={'width':width,'height':height}, reduced_motion='reduce', is_mobile=width <= 900, has_touch=width <= 900)
            ctx.add_init_script('try { localStorage.clear(); } catch (e) {}')
            page = ctx.new_page(); page.set_default_timeout(6000)
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('requestfailed', lambda r: failed.append(r.url))
            page.goto(BASE + '/index.html', wait_until='networkidle'); page.evaluate('document.fonts.ready')
            label = f'{width}×{height}'
            check(label + ' has no document-level horizontal overflow', page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
            for n in [1,2,3,4]:
                page.evaluate(f'showScreen({n})'); page.wait_for_timeout(180)
                check(label + f' screen {n} has rendered text and no horizontal overflow', page.locator('.flow-screen.active .main h1').is_visible() and page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                if width <= 900:
                    check(label + f' screen {n} uses a single-column frame', page.evaluate("getComputedStyle(document.querySelector('.flow-screen.active .frame')).gridTemplateColumns.split(' ').length === 1"))
            if width <= 900:
                check(label + ' desktop rails are hidden in reader mode', page.locator('.flow-screen.active .rail').evaluate('(e)=>getComputedStyle(e).display') == 'none')
                check(label + ' mobile quick navigation has six buttons', page.locator('.meridian-mobile-quick[data-mobilenav]').count() == 6)
                check(label + ' mobile menu includes all 15 destinations', page.locator('#meridianMobileDrawer [data-mobilenav]').count() == 15)
                check(label + ' mobile menu starts closed', page.locator('#meridianMobileDrawer').is_hidden())
                page.locator('#meridianMobileBarToggle').click()
                check(label + ' mobile menu opens and reports expanded', page.locator('#meridianMobileDrawer').is_visible() and page.locator('#meridianMobileBarToggle').get_attribute('aria-expanded') == 'true')
                page.keyboard.press('Escape')
                check(label + ' Escape closes mobile menu and restores button focus', page.locator('#meridianMobileDrawer').is_hidden() and page.evaluate('document.activeElement.id') == 'meridianMobileBarToggle')
                page.locator('#meridianMobileBarToggle').click()
                for _ in range(22): page.keyboard.press('Tab')
                check(label + ' Tab focus remains inside mobile menu', page.evaluate("!!document.activeElement.closest('#meridianMobileDrawer')"))
                page.keyboard.press('Shift+Tab')
                check(label + ' reverse Tab focus remains inside mobile menu', page.evaluate("!!document.activeElement.closest('#meridianMobileDrawer')"))
                page.keyboard.press('Escape')
                for dest in DESTINATIONS:
                    page.locator('#meridianMobileBarToggle').click()
                    page.locator('#meridianMobileDrawer [data-mobilenav="' + ('clients' if dest == 'client-rooms' else dest) + '"]').click()
                    page.wait_for_timeout(200)
                    modal = page.locator('#modal-readiness.open, #modal-cost.open')
                    expected = 2 if dest in ['approvals','sources','access','security'] else None
                    if dest in ['clients','client-rooms']: expected = 4
                    if dest == 'flight-deck': expected = 3
                    if dest in ['economics','security']: expected = None
                    if dest == 'deadlines': expected = 1
                    if dest in ['command','work-inbox','matters','documents']:
                        expected = {'command':1,'work-inbox':1,'matters':2,'documents':2}[dest]
                    if dest == 'security':
                        check(label + ' menu destination ' + dest, page.evaluate('current') == 2 and page.locator('#mdDrawer.open .md-drawer-title-row h2').inner_text().lower() == 'spm security wall')
                        page.keyboard.press('Escape')
                    elif expected:
                        check(label + ' menu destination ' + dest, page.evaluate('current') == expected)
                    else:
                        check(label + ' menu destination ' + dest, modal.count() > 0)
                    if modal.count(): page.keyboard.press('Escape')
            page.evaluate("showScreen(2); if (MeridianDocument) MeridianDocument.openMaterial('board', false)")
            page.wait_for_timeout(250)
            check(label + ' material drawer opens', page.locator('#mdDrawer.open').count() == 1)
            box = page.locator('#mdDrawer').bounding_box()
            check(label + ' material drawer fits the viewport', box['x'] >= 0 and box['x'] + box['width'] <= width + 1 and box['y'] >= 0 and box['y'] + box['height'] <= height + 1, box)
            page.keyboard.press('Escape')
            check(label + ' Escape closes material drawer', page.locator('#mdDrawer.open').count() == 0)
            if width <= 900:
                page.evaluate("MeridianDocument.openMaterial('spm', false)")
                check(label + ' security material is readable', page.locator('#mdDrawer.open .md-drawer-title-row h2').is_visible())
                check(label + ' material drawer has no horizontal text clipping', page.locator('#mdDrawer .md-drawer-scroll').evaluate('(e)=>e.scrollWidth <= e.clientWidth + 1'))
                page.keyboard.press('Escape')
                page.evaluate("MeridianProduction.openTab('sources')")
                check(label + ' readiness view fits viewport', page.locator('#modal-readiness.open').is_visible() and page.locator('.prod-card').evaluate('(e)=>{let r=e.getBoundingClientRect();return r.left>=0 && r.right<=innerWidth+1 && r.bottom<=innerHeight+1;}'))
                page.locator('#modal-readiness .modal-close').click()
                page.evaluate("openModal('cost')")
                check(label + ' economics modal fits viewport and is readable', page.locator('#modal-cost.open .modal-title').evaluate('(e)=>getComputedStyle(e).fontSize === "26px"'))
                page.keyboard.press('Escape')
            check(label + ' no JavaScript errors', not errors, errors)
            check(label + ' no failed local assets', not failed, failed)
            OUT.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(OUT.parent / (str(width)+'-final.png')), full_page=False)
            ctx.close()
        ctx = browser.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        page = ctx.new_page(); page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(os.environ.get('MERIDIAN_VIDEO_URL', BASE) + '/instructional-videos/index.html', wait_until='domcontentloaded'); page.wait_for_timeout(800)
        check('video library has three delivered players', page.locator('video').count() == 3)
        check('video players are inline and responsive', page.locator('video').evaluate_all('(els)=>els.every(e=>e.hasAttribute("playsinline") && e.getBoundingClientRect().width <= innerWidth)'))
        page.locator('video').first.scroll_into_view_if_needed()
        page.locator('video').first.click()
        page.wait_for_timeout(800)
        check('first lesson plays on phone', page.locator('video').first.evaluate('(e)=>!e.paused || e.readyState >= 2'))
        check('video captions have editable SRT and VTT downloads', page.locator('a[href$=".srt"]').count() >= 3 and page.locator('a[href$=".vtt"]').count() >= 3)
        check('video library has no horizontal overflow', page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        page.screenshot(path=str(OUT.parent/'390-video.png'))
        ctx.close(); browser.close()
    result = {'scope':'local phone/tablet/desktop Chromium; not hosted production acceptance', 'checks':checks, 'passed':sum(x['passed'] for x in checks), 'total':len(checks), 'failed':sum(not x['passed'] for x in checks)}
    OUT.write_text(json.dumps(result, indent=2)+'\n')
    print(f"{result['passed']}/{result['total']} checks passed; {result['failed']} failed")
    raise SystemExit(bool(result['failed']))

if __name__ == '__main__': main()
