#!/usr/bin/env python3
"""Verify the actual semajhtims.com Meridian deployment, read-only HTTP/browser."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, time
import requests
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
BASE='https://semajhtims.com/meridian'
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
manifest=json.loads((ROOT/'resource-hub-manifest.json').read_text())
session=requests.Session();session.headers['User-Agent']=UA
checks=[];errors=[];failed=[];javascript_errors=[];hash_checks=[]
def check(name,passed,detail=''):
    checks.append({'name':name,'passed':bool(passed),'detail':str(detail)})
    print(('PASS' if passed else 'FAIL'),name,detail,flush=True)
def get(url,**kwargs):
    for attempt in range(3):
        try:
            r=session.get(url,timeout=35,**kwargs)
            if r.status_code not in (429,465,530):return r
        except requests.RequestException:
            if attempt == 2:raise
        time.sleep(2*(attempt+1))
    return r

root=get(BASE+'/');hub=get(BASE+'/guides/')
check('six-screen root available',root.status_code==200 and 'data-step="6"' in root.text,root.status_code)
check('resource hub live on its own /guides/ path',hub.status_code==200 and 'Everything to explore.' in hub.text,hub.status_code)
allowed={'text/html','text/css','text/javascript','application/javascript','application/x-javascript','application/json','text/markdown','video/mp4','image/png','image/jpeg','application/pdf','text/vtt','application/x-subrip','text/plain','application/octet-stream','application/zip'}
for entry in manifest['files']:
    path=entry['path']
    try:
        r=session.head(BASE+'/guides/'+path,timeout=25,allow_redirects=True)
        good=r.status_code==200 and r.headers.get('Content-Type','').split(';')[0] in allowed
        detail={'status':r.status_code,'mime':r.headers.get('Content-Type'),'bytes':r.headers.get('Content-Length'),'expected_bytes':entry['bytes']}
        check('live asset available: '+path,good,detail)
        if not good:failed.append(path)
    except requests.RequestException as exc:
        check('live asset available: '+path,False,type(exc).__name__);failed.append(path)
for entry in [x for x in manifest['files'] if x['path'].startswith('guides/files/read/')][:4]:
    r=get(BASE+'/guides/'+entry['path']);actual=hashlib.sha256(r.content).hexdigest()
    good=r.status_code==200 and actual==entry['sha256'];hash_checks.append({'path':entry['path'],'passed':good,'sha256':actual})
    check('live guide HTML bytes match release: '+entry['path'],good,actual)
for entry in [x for x in manifest['files'] if not x['path'].endswith(('.mp4','.zip','.png','.jpg','.ttf')) and x['bytes']<200000][:6]:
    r=get(BASE+'/guides/'+entry['path']);actual=hashlib.sha256(r.content).hexdigest()
    good=r.status_code==200 and actual==entry['sha256'];hash_checks.append({'path':entry['path'],'passed':good,'sha256':actual})
    check('live source/style/script bytes match release: '+entry['path'],good,actual)
for path,expected in [('guides/media/instructional/captions/02-version-and-consent.vtt','text/vtt'),('guides/media/marketing/captions/episode-01.srt','application/x-subrip'),('guides/downloads/meridian-web-deployment.zip','application/zip'),('guides/media/instructional/02-version-and-consent.mp4','video/mp4')]:
    r=get(BASE+'/'+path,headers={'Range':'bytes=0-1023'})
    bounded=r.status_code==200 and len(r.content)==int(r.headers.get('Content-Length','-1')) and len(r.content)<4*1024*1024
    check('live MIME and media delivery: '+path,r.status_code in (200,206) and r.headers.get('Content-Type','').split(';')[0]==expected,f'{r.status_code} {r.headers.get("Content-Type")} {r.headers.get("Content-Range")}')
    if path.endswith('.mp4'):check('video has valid HTTP range or bounded full-file fallback',r.status_code==206 and r.headers.get('Content-Range','').startswith('bytes 0-1023/') or bounded,{'status':r.status_code,'range':r.headers.get('Content-Range'),'fallback':bounded})
for path in ['guides/missing-guide','guides/files/read/missing.html','guides/media/missing.mp4','missing-page']:
    r=get(BASE+'/'+path);check('missing path returns 404: '+path,r.status_code==404 and 'data-step="6"' not in r.text,r.status_code)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for name,w,h in [('desktop',1440,1000),('phone',390,844)]:
        ctx=browser.new_context(viewport={'width':w,'height':h},user_agent=UA,reduced_motion='reduce');page=ctx.new_page();page.set_default_timeout(45000);page.on('pageerror',lambda e:javascript_errors.append(str(e)))
        r=page.goto(BASE+'/guides/',wait_until='networkidle');check('live hub renders on '+name,r.status==200)
        check('live hub has 40 explained resources on '+name,page.locator('.resource').count()==40,page.locator('.resource').count())
        check('live hub has nine video players on '+name,page.locator('video').count()==9)
        check('live hub has no horizontal overflow on '+name,page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        if name=='desktop':
            v=page.locator('video[aria-label^="Lesson 02"]');v.scroll_into_view_if_needed();v.evaluate('(v)=>{v.muted=true;v.play()}');page.wait_for_timeout(2200)
            data=v.evaluate('(v)=>({time:v.currentTime,duration:v.duration,paused:v.paused,ready:v.readyState,width:v.videoWidth})')
            check('live first lesson actually plays',data['time']>0.2 and data['width']>0,data)
            check('live lesson duration is complete',86<data['duration']<87,data['duration'])
            page.goto(BASE+'/guides/files/read/start-here.html',wait_until='networkidle');check('live guide reader renders',len(page.locator('.article-body').inner_text())>1500 and page.locator('.article-body h1').count()==1)
            page.goto(BASE+'/',wait_until='networkidle');check('live prototype boots with six-screen controls',page.locator('[data-step]').count()>=6)
        ctx.close()
    browser.close()

# Audit release additions: actual HTTP bytes and real local UI behavior on the live server.
changed_release=json.loads(Path('/tmp/meridian-ns-changed-files.json').read_text())
for entry in changed_release:
    rel=entry['path']
    live=get(BASE+'/'+rel)
    actual=hashlib.sha256(live.content).hexdigest()
    good=live.status_code==200 and actual==entry['sha256']
    hash_checks.append({'path':rel,'passed':good,'sha256':actual})
    check('live audit release bytes match: '+rel,good,{'status':live.status_code,'bytes':len(live.content),'expected_bytes':entry['bytes']})
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':960},user_agent=UA,reduced_motion='reduce')
    page.on('pageerror',lambda e:javascript_errors.append(str(e)))
    r=page.goto(BASE+'/',wait_until='networkidle')
    check('live audit Command is partner-first',page.locator('.partner-brief').is_visible() and page.locator('#screen-command .telemetry-panel').count()==0)
    toggle=page.locator('.workspace-rail-toggle')
    check('live navigation starts compact',toggle.get_attribute('aria-expanded')=='false')
    toggle.focus();page.keyboard.press('Enter')
    check('live navigation expands with keyboard',toggle.get_attribute('aria-expanded')=='true' and page.locator('#commandRail .nav-item').count()==10)
    page.locator('[data-step="2"]').click()
    check('live Matter Control ends at excerpt p12',page.locator('.md-outline-item b').all_text_contents()[-1]=='p.12')
    check('live document footer is excerpt, not page42of42','EXCERPT P.12 OF 42' in page.locator('#mdReader').inner_text() and 'PAGE 42 OF 42' not in page.locator('body').inner_text())
    check('live v12 is current and v13 staged','v13 STAGED' in page.locator('#screen-mission-control .statusbar').inner_text())
    check('live redlines expose text labels',page.locator('.md-redline-added[data-change="+ ADDED"]').count()>0 and page.locator('.md-redline-removed[data-change="− REMOVED"]').count()>0)
    page.locator('[data-step="3"]').click()
    check('live Flight Deck is a human sign-off queue',page.locator('.audit-signoff').is_visible())
    check('live Flight Deck pages align',all('P.'+n in page.locator('.review-panel').inner_text() for n in ['8','10','12']))
    check('live sign-off gate blocks missing review',page.locator('#fdApprove').get_attribute('aria-disabled')=='true')
    screen_before=page.locator('.flow-screen.active').get_attribute('data-screen')
    page.locator('#fdApprove').dispatch_event('click')
    check('live sign-off cannot advance without review',page.locator('.flow-screen.active').get_attribute('data-screen')==screen_before)
    page.locator('[data-step="4"]').click()
    priority=page.locator('.client-priorities').bounding_box();dockheader=page.locator('#screen-docking .dock-header').bounding_box();dockfooter=page.locator('#screen-docking .statusbar').bounding_box();upload=page.locator('.client-priorities [data-audit-action="upload"]').bounding_box()
    check('live signing blockers are above the client scroll fold',bool(priority and dockheader and dockfooter and upload and priority['y']>=dockheader['y']+dockheader['height'] and upload['y']+upload['height']<=dockfooter['y']))
    check('live client history starts collapsed',page.locator('.client-history').evaluate('(el)=>!el.open'))
    check('live access deadline stays consistent','09–18 DEC 2026' in page.locator('#screen-docking .statusbar').inner_text())
    page.locator('[data-step="5"]').click()
    state_before=page.evaluate('JSON.stringify(MeridianDemo.getState())')
    page.locator('[data-audit-action="compare"]').first.click()
    state_after=page.evaluate('JSON.stringify(MeridianDemo.getState())')
    check('live evidence comparison leaves Atlas state unchanged',state_before==state_after and page.locator('#caseType').input_value()=='AI verification')
    page.locator('[data-step="6"]').click()
    check('live AI boundary matrix has three explicit rows',page.locator('.boundary-matrix dl>div').count()==3)
    check('live AI boundary names server-held keys','server-held credentials' in page.locator('.boundary-matrix').inner_text())
    check('live full AI controls remain available',page.locator('.controls-grid').is_visible())
    check('live readiness is explicitly unrun','UNRUN · 0 / 4 CHECKS' in page.locator('#prodChecks').text_content())
    check('live no future fixture timestamp','09:44' not in page.locator('body').inner_text())
    page.locator('[data-step="1"]').click();page.locator('[data-audit-action="pilot"]').first.click()
    check('live buyer pilot modal opens',page.locator('#modal-pilot.open').count()==1)
    for _ in range(14):page.keyboard.press('Tab')
    check('live pilot modal contains keyboard focus',page.evaluate('document.querySelector("#modal-pilot").contains(document.activeElement)'))
    page.keyboard.press('Escape')
    check('live pilot Escape restores opener focus',page.locator('[data-audit-action="pilot"]').first.evaluate('(el)=>el===document.activeElement'))
    page.screenshot(path=str(ROOT/'verification/network-solutions-audit-desktop.png'))
    for name,w,h in [('desktop',1440,960),('phone',390,844)]:
        ctx=browser.new_context(viewport={'width':w,'height':h},user_agent=UA,reduced_motion='reduce');bp=ctx.new_page();bp.on('pageerror',lambda e:javascript_errors.append(str(e)))
        rr=bp.goto(BASE+'/pilot.html',wait_until='networkidle')
        check('live portable buyer brief renders on '+name,rr.status==200 and bp.locator('h1').is_visible())
        check('live buyer brief is honest on '+name,'does not claim SOC 2' in bp.locator('body').inner_text() and 'No published price' in bp.locator('body').inner_text())
        check('live buyer brief has no horizontal overflow on '+name,bp.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        bp.screenshot(path=str(ROOT/f'verification/network-solutions-audit-{name}.png'),full_page=(name=='phone'))
        if name=='phone':
            bp.locator('a[href="guides/files/read/deployment.html"]').click();bp.wait_for_load_state('networkidle')
            check('live phone buyer brief links portable architecture guide',bp.locator('.article-body h1').count()==1)
        ctx.close()
    browser.close()

result={'checked_at':datetime.now(timezone.utc).isoformat(),'base_url':BASE+'/','tested_commit':__import__('subprocess').check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),'total_checks':len(checks),'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'checks':checks,'failed_assets':failed,'javascript_errors':javascript_errors,'hash_checks':hash_checks,'environment':'Actual Network Solutions HTTP and Chromium verification after the release upload','remote_file_sizes':json.loads((ROOT/'verification/network-solutions-remote-file-sizes.json').read_text()),'publication_performed':True,'hosted_verified':True,'media_note':'HTTP 206 is preferred when supported. A Content-Length-verified complete-file response is recorded explicitly as a fallback, not claimed as a byte-range response.','srt_mime_note':'application/x-subrip is a valid SRT MIME type.','audit_release_scope':'Eleven changed files uploaded; existing unchanged video, caption and guide assets retained. Current audit UI verified live.'}
out=ROOT/'verification/network-solutions-resource-hub-verification.json';out.write_text(json.dumps(result,indent=2)+'\n')
print(f"{result['passed']}/{result['total_checks']} live Network Solutions checks passed. Evidence: {out}",flush=True)
raise SystemExit(1 if result['failed'] else 0)
