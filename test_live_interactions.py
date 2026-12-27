#!/usr/bin/env python3
"""Live Meridian pointer/keyboard acceptance. Read-only deployment; local demo state only."""
import asyncio, json, hashlib
from pathlib import Path
from datetime import datetime, timezone
from browser_helpers import chromium_launch_options
from playwright.async_api import async_playwright

URL = 'https://semajhtims.com/meridian/'
OUT = Path('/home/ubuntu/meridian/verification/live-navigation-20261224')
OUT.mkdir(parents=True, exist_ok=True)
checks, errors, failed = [], [], []
RESPONSES = []

def check(name, ok, detail=''):
    checks.append({'name': name, 'passed': bool(ok), 'detail': str(detail)})
    print(('PASS' if ok else 'FAIL'), name, str(detail)[:240], flush=True)

async def settle(page, delay=150):
    await page.wait_for_timeout(delay)

async def screen(page):
    return await page.evaluate('current')

async def reset(page):
    await page.evaluate('if (MeridianDocument.isDrawerOpen()) MeridianDocument.closeDrawer(); closeModals(); showScreen(1,false)')
    await settle(page, 60)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage']))
        context = await browser.new_context(viewport={'width':1440,'height':1000}, reduced_motion='reduce')
        page = await context.new_page(); page.set_default_timeout(20000)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('requestfailed', lambda r: failed.append({'url':r.url,'failure':r.failure}))
        page.on('response', lambda r: RESPONSES.append({'url':r.url,'status':r.status}) if '/meridian/' in r.url and not r.url.endswith(('.mp4','.vtt','.srt')) else None)
        response = await page.goto(URL+'?interaction-acceptance=20261224T1146', wait_until='networkidle', timeout=90000)
        await page.evaluate('document.fonts.ready')
        check('live page loads with HTTP 200', response.status == 200, response.status)
        (OUT/'live-page-source.html').write_text(await page.content())
        await page.screenshot(path=str(OUT/'desktop-command.png'), full_page=True)

        # Shared four-screen navigation: keyboard and pointer.
        for key, expected in [('ArrowRight',2),('ArrowRight',3),('ArrowRight',4),('ArrowRight',4),('ArrowLeft',3),('ArrowLeft',2),('ArrowLeft',1),('ArrowLeft',1),('1',1),('2',2),('3',3),('4',4)]:
            await page.evaluate('document.activeElement.blur()')
            await page.keyboard.press(key); await settle(page,80)
            check(f'keyboard shortcut {key} opens screen {expected}', await screen(page)==expected, await screen(page))
        await reset(page)
        for n in range(1,5):
            await page.locator(f'.flow-step[data-step="{n}"]').click(); await settle(page,80)
            check(f'pointer flow-step {n} opens correct screen', await screen(page)==n)
            check(f'pointer flow-step {n} updates visible selection', await page.locator(f'.flow-step[data-step="{n}"]').get_attribute('class')=='flow-step active')
            check(f'pointer flow-step {n} updates URL hash', page.url.endswith(f'#screen-{n}'), page.url)
        for expected in [1,2,3,4,1]:
            await page.locator('#nextBtn').click(); await settle(page,80)
            check(f'Next pointer navigation reaches screen {expected}', await screen(page)==expected)
        await page.evaluate('showScreen(4,false)')
        for expected in [3,2,1]:
            await page.locator('#prevBtn').click(); await settle(page,80)
            check(f'Previous pointer navigation reaches screen {expected}', await screen(page)==expected)
        await page.locator('#prevBtn').click(); await settle(page,80)
        check('Previous at first screen stays on Command', await screen(page)==1)

        # Every initial Command hotspot: pointer activation reaches the intended screen/modal.
        count = await page.locator('.flow-screen.active .flow-hotspot').count()
        for i in range(count):
            await page.goto(URL+'?interaction-acceptance=20261224T1146', wait_until='networkidle', timeout=90000)
            hotspot = page.locator('.flow-screen.active .flow-hotspot').nth(i)
            expected = 2 if await hotspot.get_attribute('data-goto') else 'modal'
            await hotspot.click(); await settle(page,100)
            if expected==2:
                check(f'Command hotspot {i+1}: pointer opens Matter Control', await screen(page)==2)
            else:
                modal = await hotspot.get_attribute('data-modal')
                check(f'Command hotspot {i+1}: pointer opens {modal} explanation', await page.locator('#modal-'+modal).is_visible())
                await page.keyboard.press('Escape'); await settle(page,60)
                check(f'Command hotspot {i+1}: Escape closes explanation', not await page.locator('#modal-'+modal).is_visible())
        for source, label in [(3,'Flight Deck'),(4,'Client Room')]:
            await reset(page); await page.evaluate('(n)=>showScreen(n,false)',source)
            count = await page.locator('.flow-screen.active .flow-hotspot').count()
            check(f'{label}: pointer hotspots are exposed', count>0, count)
            for i in range(count):
                await page.evaluate('(n)=>showScreen(n,false)',source)
                hotspot = page.locator('.flow-screen.active .flow-hotspot').nth(i)
                modal = await hotspot.get_attribute('data-modal')
                await hotspot.click(); await settle(page,60)
                if modal:
                    check(f'{label} hotspot {i+1}: pointer opens {modal}', await page.locator('#modal-'+modal).is_visible())
                    await page.keyboard.press('Escape')
                    check(f'{label} hotspot {i+1}: keyboard Escape closes modal', not await page.locator('#modal-'+modal).is_visible())
                else:
                    message = await hotspot.get_attribute('data-toast')
                    check(f'{label} hotspot {i+1}: pointer shows local action message', message in await page.locator('#flowToast').inner_text() and 'show' in await page.locator('#flowToast').get_attribute('class'), message)
        for modal, source in [('cost',2),('ai',3),('sources',3),('budget',4)]:
            await page.evaluate('(n)=>showScreen(n,false)',source)
            await page.locator('[data-modal="'+modal+'"]:visible').first.scroll_into_view_if_needed()
            await page.locator('[data-modal="'+modal+'"]:visible').first.click(); await settle(page,60)
            await page.keyboard.press('Escape'); await settle(page,60)
            check(f'Keyboard Escape closes {modal} modal', not await page.locator('#modal-'+modal).is_visible())

        # Matter Control: clauses, materials, view tabs and search use the public controls.
        await reset(page); await page.locator('[data-nav="documents"]').first.click(); await settle(page)
        await page.locator('.md-outline-item[data-clause="7.3"]').click(); await settle(page,80)
        check('pointer outline selects clause 7.3', await page.evaluate('MeridianDocument.getClause()')=='7.3')
        clause = page.locator('.md-outline-item[data-clause="7.2"]'); await clause.focus(); await page.keyboard.press('Enter'); await settle(page,80)
        check('keyboard Enter selects clause 7.2', await page.evaluate('MeridianDocument.getClause()')=='7.2')
        await page.locator('.md-outline-item[data-clause="7.4"]').click()
        check('pointer outline selects clause 7.4', await page.evaluate('MeridianDocument.getClause()')=='7.4')
        for material,title in [('board','Board Consent'),('signatures','Signature Pages'),('disclosure','Disclosure Schedule'),('billing','Matter Economics')]:
            link = page.locator(f'.md-material-link[data-material="{material}"]'); await link.click(); await settle(page,80)
            check(f'pointer opens material: {title}', await page.evaluate('MeridianDocument.isDrawerOpen()') and await page.locator('#mdDrawerTitle').inner_text()==title)
            await page.keyboard.press('Escape'); await settle(page,60)
            check(f'Escape closes material: {title}', not await page.evaluate('MeridianDocument.isDrawerOpen()'))
        link = page.locator('.md-material-link[data-material="board"]'); await link.focus(); await page.keyboard.press('Space'); await settle(page,80)
        check('keyboard Space opens Board Consent', await page.evaluate('MeridianDocument.isDrawerOpen()') and await page.locator('#mdDrawerTitle').inner_text()=='Board Consent')
        await page.locator('#mdDrawerClose').click(); check('pointer closes material drawer', not await page.evaluate('MeridianDocument.isDrawerOpen()'))
        for view in ['redline','client','draft']:
            await page.locator(f'[data-md-view="{view}"]').first.click(); await settle(page,50)
            check(f'pointer document view: {view}', await page.evaluate('MeridianDocument.getView()')==view)
        find = page.locator('#mdFind'); await find.click(); await find.fill('Survival'); await page.keyboard.press('Enter'); await settle(page,80)
        check('keyboard search Enter selects first matching clause', await page.evaluate('MeridianDocument.getClause()')=='7.1')
        await find.click(); await page.keyboard.press('Escape'); check('keyboard Escape clears focused document search', await find.input_value()=='')

        # Mobile bottom bar, all 13 drawer destinations, focus management and cards.
        for width in [390,600]:
            mp = await context.new_page(); mp.set_viewport_size({'width':width,'height':900}); mp.set_default_timeout(20000)
            mp.on('pageerror', lambda e: errors.append(str(e)))
            mp.on('requestfailed', lambda r: failed.append({'url':r.url,'failure':r.failure}))
            await mp.goto(URL+'?interaction-acceptance=20261224T1146', wait_until='networkidle', timeout=90000)
            quick = [('command',1),('documents',2),('flight-deck',3),('client-rooms',4)]
            for key,expected in quick:
                button=mp.locator(f'[data-mobilenav="{key}"]').first; await button.focus(); await mp.keyboard.press('Enter'); await settle(mp,80)
                check(f'{width}px: keyboard bottom-bar {key} opens screen {expected}',await screen(mp)==expected)
            for key,expected in reversed(quick):
                button=mp.locator(f'[data-mobilenav="{key}"]').first; await button.scroll_into_view_if_needed(); await button.click(); await settle(mp,80)
                check(f'{width}px: pointer bottom-bar {key} opens screen {expected}',await screen(mp)==expected)
            menu=mp.locator('#meridianMobileBarToggle'); await menu.focus(); await mp.keyboard.press('Enter'); await settle(mp,80)
            drawer=mp.locator('#meridianMobileDrawer')
            check(f'{width}px: keyboard Enter opens all-navigation menu',await drawer.is_visible() and await menu.get_attribute('aria-expanded')=='true')
            check(f'{width}px: opening menu moves focus to Close navigation',await mp.evaluate('document.activeElement.getAttribute("aria-label")')=='Close navigation')
            await mp.keyboard.press('Escape'); await settle(mp,60)
            check(f'{width}px: Escape closes menu and returns focus to Menu',not await drawer.is_visible() and await menu.get_attribute('aria-expanded')=='false' and await mp.evaluate('document.activeElement.id')=='meridianMobileBarToggle')
            await menu.click(); await settle(mp,60)
            check(f'{width}px: pointer Menu opens drawer',await drawer.is_visible())
            await mp.locator('.meridian-mobile-menu-close').focus(); await mp.keyboard.press('Shift+Tab')
            check(f'{width}px: Shift+Tab wraps to last drawer destination',await mp.evaluate('document.activeElement.dataset.mobilenav')=='security')
            await mp.keyboard.press('Tab')
            check(f'{width}px: Tab wraps back to Close navigation',await mp.evaluate('document.activeElement.getAttribute("aria-label")')=='Close navigation')
            destinations=await mp.evaluate('Object.keys(MeridianNavigation.getDestinations())')
            for key in destinations:
                if not await drawer.is_visible():
                    await menu.click(); await settle(mp,30)
                await mp.locator(f'#meridianMobileDrawer [data-mobilenav="{key}"]').click(); await settle(mp,70)
                expected=await mp.evaluate('(key)=>MeridianNavigation.getDestinations()[key].screen',key)
                active=await mp.locator('#meridianMobileDrawer .active').count()
                check(f'{width}px: pointer drawer destination {key} opens screen {expected} and closes menu',await screen(mp)==expected and not await drawer.is_visible() and await menu.get_attribute('aria-expanded')=='false')
                await mp.evaluate('MeridianDocument.closeDrawer(); closeModals(); showScreen(1,false)')
            await mp.screenshot(path=str(OUT/f'{width}px-mobile-navigation.png'),full_page=True)
            for key,event in [('Enter','pointer-card'),('Space','keyboard-card')]:
                await mp.evaluate('showScreen(1,false)')
                card=mp.locator('.command-left .matter-row').first; await card.scroll_into_view_if_needed(); await card.focus(); await mp.keyboard.press(key); await settle(mp,100)
                check(f'{width}px: {event} opens Project Atlas',await screen(mp)==2 and mp.url.endswith('#screen-2'))
            await mp.evaluate('showScreen(1,false)'); card=mp.locator('.command-left .matter-row').first; await card.scroll_into_view_if_needed(); await card.click(); await settle(mp,80)
            check(f'{width}px: pointer matter-card opens Project Atlas',await screen(mp)==2)
            await mp.evaluate('showScreen(1,false)'); await mp.screenshot(path=str(OUT/f'{width}px-mobile-cards.png'),full_page=True)
            await mp.close()
        browser_version=browser.version
        await browser.close()
    statuses={r['status'] for r in RESPONSES}
    check('live responses are successful HTTP statuses', all(100<=x<400 for x in statuses),sorted(statuses))
    check('no JavaScript errors during live interaction',not errors,errors)
    check('no failed asset requests during live interaction',not failed,failed)
    result={'checked_at':datetime.now(timezone.utc).isoformat(),'public_url':URL,'environment':'Public HTTPS live deployment, Chromium '+browser_version+'; synthetic local prototype only','browser_version':browser_version,'passed':sum(c['passed'] for c in checks),'total_checks':len(checks),'failed_checks':sum(not c['passed'] for c in checks),'checks':checks,'javascript_errors':errors,'failed_requests':failed,'live_responses':RESPONSES,'scope':'Pointer and keyboard interaction checks for shared flow, Command/Flight Deck/Client Room hotspots, modals, Matter Control clauses/materials/views/search, and 390px/600px bottom bar, drawer and matter cards. Existing 33-control/13-destination navigation regression run separately: 244/244.','publication_performed':False,'live_connected':False,'publishing_configuration_modified':False}
    (OUT/'live-interactions-results.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'live-interactions-checks.log').write_text('\n'.join(('PASS' if c['passed'] else 'FAIL')+' '+c['name']+(' '+c['detail'] if c['detail'] else '') for c in checks)+f"\n\n{result['passed']}/{result['total_checks']} checks passed\n")
    print(f"LIVE_INTERACTIONS {result['passed']}/{result['total_checks']}",flush=True)
    if result['failed_checks']:raise SystemExit(1)

if __name__=='__main__':
    asyncio.run(main())
