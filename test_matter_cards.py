#!/usr/bin/env python3
"""Responsive portfolio-card acceptance; synthetic local prototype only."""
import asyncio,json,pathlib
from browser_helpers import chromium_launch_options
from playwright.async_api import async_playwright
ROOT=pathlib.Path(__file__).resolve().parent
EVIDENCE=ROOT/'verification/matter-cards';EVIDENCE.mkdir(parents=True,exist_ok=True)
async def main():
 results=[]
 async with async_playwright() as p:
  browser=await p.chromium.launch(**chromium_launch_options(headless=True,args=['--no-sandbox','--disable-dev-shm-usage']))
  for width,height in [(320,844),(390,844),(600,900),(768,1024),(1440,900)]:
   page=await browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1)
   await page.goto('http://127.0.0.1:3000/#screen-1',wait_until='networkidle')
   await page.evaluate('document.fonts.ready')
   await page.wait_for_timeout(700)
   mobile=width<=600
   rows=await page.locator('.command-left .matter-row').evaluate_all('''rows=>rows.map(r=>{const title=r.querySelector('.matter-title'),ref=r.querySelector('.matter-reference'),client=r.querySelector('.matter-client'),next=r.querySelector('.matter-next strong'),owner=r.querySelector('.matter-owner-name');const style=getComputedStyle(r),n=getComputedStyle(next),t=getComputedStyle(title),o=getComputedStyle(owner);return{title:title.textContent.trim(),reference:ref.textContent.trim(),client:client.textContent.trim(),next:next.textContent.trim(),owner:owner.textContent.trim(),role:r.getAttribute('role'),tabindex:r.tabIndex,aria:r.getAttribute('aria-label'),height:r.getBoundingClientRect().height,width:r.getBoundingClientRect().width,display:style.display,columns:style.gridTemplateColumns,titleSize:t.fontSize,nextSize:n.fontSize,ownerSize:o.fontSize,clientDisplay:getComputedStyle(client).display,referenceDisplay:getComputedStyle(ref).display}})''')
   table_head=await page.locator('.command-left .matter-table .table-head').evaluate('e=>getComputedStyle(e).display')
   overflow=await page.evaluate('document.documentElement.scrollWidth>innerWidth')
   checks=[]
   def check(name,ok,actual):checks.append({'name':name,'passed':bool(ok),'actual':actual})
   check('six cards',len(rows)==6,len(rows));check('no horizontal overflow',not overflow,overflow);check('table header mode','none' if mobile else 'grid',table_head)
   for r in rows:
    check(r['title']+' reference present',bool(r['reference']),r['reference']);check(r['title']+' client separate',bool(r['client']),r['client']);check(r['title']+' deadline owner present',bool(r['next'] and r['owner']),{'next':r['next'],'owner':r['owner']});check(r['title']+' accessible role',r['role']=='button' and r['tabindex']==0,r['role']);check(r['title']+' descriptive label',all(v in r['aria'] for v in [r['title'],r['client'],r['next'],r['owner']]),r['aria'])
    if mobile:
     check(r['title']+' card layout',r['display']=='grid' and len(r['columns'].split())==2,r['columns']);check(r['title']+' readable title',float(r['titleSize'][:-2])>=19,r['titleSize']);check(r['title']+' readable deadline',float(r['nextSize'][:-2])>=15,r['nextSize']);check(r['title']+' separate identity lines',r['clientDisplay']=='block' and r['referenceDisplay']=='block',{'client':r['clientDisplay'],'reference':r['referenceDisplay']});check(r['title']+' usable card target',r['height']>=180 and r['width']>=240,{'height':r['height'],'width':r['width']})
   await page.screenshot(path=str(EVIDENCE/f'{width}-command.png'),full_page=True)
   if mobile:
    card=page.locator('.command-left .matter-row').first
    await card.scroll_into_view_if_needed()
    await page.screenshot(path=str(EVIDENCE/f'{width}-matter-cards.png'))
    await card.focus();await page.keyboard.press('Enter')
    check('Enter opens matter','active' in (await page.locator('.flow-screen[data-screen="2"]').get_attribute('class')),await page.locator('.flow-screen[data-screen="2"]').get_attribute('class'))
    await page.goto('http://127.0.0.1:3000/#screen-1',wait_until='networkidle')
    card=page.locator('.command-left .matter-row').first;await card.focus();await page.keyboard.press('Space')
    check('Space opens matter','active' in (await page.locator('.flow-screen[data-screen="2"]').get_attribute('class')),await page.locator('.flow-screen[data-screen="2"]').get_attribute('class'))
   result={'viewport':[width,height],'mode':'mobile-cards' if mobile else 'desktop-table','checks':checks,'passed':all(c['passed'] for c in checks),'screenshots':[str(x) for x in sorted(EVIDENCE.glob(f'{width}-*.png'))]};results.append(result)
   print(width,result['passed'],sum(c['passed'] for c in checks),'/',len(checks),flush=True)
   await page.close()
  await browser.close()
 summary={'checks_passed':sum(c['passed'] for r in results for c in r['checks']),'checks_total':sum(len(r['checks']) for r in results),'results':results,'live_connected':False,'public_website_modified':False,'publishing_configuration_modified':False}
 (ROOT/'verification/matter-cards-verification.json').write_text(json.dumps(summary,indent=2)+'\n')
 if not all(r['passed'] for r in results):raise SystemExit(1)
if __name__=='__main__':asyncio.run(main())
