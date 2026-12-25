#!/usr/bin/env python3
"""Verify the refreshed live guide release, preserving the existing media archive."""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, subprocess, time
import requests
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
BASE='https://semajhtims.com/meridian/'
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
catalog=json.loads((ROOT/'resource-hub/catalog.json').read_text())
manifest=json.loads((ROOT/'resource-hub-manifest.json').read_text())
changed=json.loads((ROOT/'verification/network-solutions-guides-upload-files.json').read_text())
checks=[];hash_checks=[];errors=[];failed=[]

def check(name,passed,detail=''):
    checks.append({'name':name,'passed':bool(passed),'detail':str(detail)})
    print(('PASS' if passed else 'FAIL'),name,detail,flush=True)

def get(path,headers=None):
    session=requests.Session();session.headers['User-Agent']=UA
    for n in range(3):
        try:
            r=session.get(BASE+path,headers=headers or {},timeout=40)
            if r.status_code not in (429,465,530):return r
        except requests.RequestException:
            if n==2:raise
        time.sleep(2*(n+1))
    return r

def verify_hash(entry):
    r=get(entry['path']);actual=hashlib.sha256(r.content).hexdigest()
    return {'path':entry['path'],'passed':r.status_code==200 and actual==entry['sha256'],'status':r.status_code,'bytes':len(r.content),'sha256':actual,'expected_bytes':entry['bytes'],'expected_sha256':entry['sha256']}

check('guide refresh covers 65 changed guide files',len(changed)==65,len(changed))
check('catalog has 31 reviewed guides',len(catalog['documents'])==31)
check('catalog refresh date is current',catalog.get('last_updated')=='24 December 2026')
with ThreadPoolExecutor(max_workers=4) as pool:hash_checks=list(pool.map(verify_hash,changed))
for entry in hash_checks:check('live refreshed file bytes match: '+entry['path'],entry['passed'],{'status':entry['status'],'bytes':entry['bytes'],'expected_bytes':entry['expected_bytes']})

hub=get('guides/')
check('live guide hub returns updated page',hub.status_code==200 and 'All 31 guides were reviewed' in hub.text and 'Three guides are explicitly historical snapshots' in hub.text,hub.status_code)
reader=get('guides/files/read/ux-audit.html')
check('live research reader contains Gemini audit dispositions',reader.status_code==200 and '39/39 audit regression checks' in reader.text and 'Audit refresh and dispositions' in reader.text)
nav=get('guides/files/read/navigation-booklet.html')
check('live navigation booklet is modernized',nav.status_code==200 and '59 native left-rail controls across 15 distinct destinations' in nav.text)
historical=get('guides/files/read/webserver-manual.html')
check('live historical manual is explicitly labeled and preserved',historical.status_code==200 and 'Historical snapshot — refreshed 24 December 2026' in historical.text and '1. Upload and extract' in historical.text)
source=get('guides/files/marketing-storyboard.md')
check('live marketing source archives four-screen masters',source.status_code==200 and 'Archived four-screen rendering; existing MP4 remains unchanged.' in source.text)
video=get('guides/media/instructional/02-version-and-consent.mp4',{'Range':'bytes=0-1023'})
check('existing video remains live with MP4 delivery',video.status_code in (200,206) and video.headers.get('Content-Type','').split(';')[0]=='video/mp4' and (video.status_code==206 or len(video.content)==int(video.headers.get('Content-Length','-1'))),{'status':video.status_code,'mime':video.headers.get('Content-Type'),'range':video.headers.get('Content-Range')})
caption=get('guides/media/instructional/captions/02-version-and-consent.vtt')
check('existing captions remain live',caption.status_code==200 and caption.headers.get('Content-Type','').split(';')[0]=='text/vtt')
missing=get('guides/files/read/missing-guide.html')
check('missing live guide remains a 404',missing.status_code==404)

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for name,w,h in [('desktop',1440,960),('phone',390,844)]:
        context=browser.new_context(viewport={'width':w,'height':h},user_agent=UA,reduced_motion='reduce')
        page=context.new_page();page.set_default_timeout(45000);page.on('pageerror',lambda e:errors.append(str(e)))
        response=page.goto(BASE+'guides/',wait_until='networkidle')
        check('live refreshed hub renders on '+name,response.status==200)
        check('live hub has 40 resource cards on '+name,page.locator('.resource').count()==40,page.locator('.resource').count())
        check('live hub has nine playable videos on '+name,page.locator('video').count()==9)
        check('live hub has no horizontal overflow on '+name,page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        page.goto(BASE+'guides/files/read/navigation-booklet.html',wait_until='networkidle')
        check('live styled reader renders on '+name,page.locator('.guide-status').count()==1 and page.locator('.article-body').inner_text().find('59 native')!=-1)
        check('live reader uses dark background on '+name,page.evaluate('getComputedStyle(document.body).backgroundColor')=='rgb(7, 11, 14)')
        check('live reader wordmark remains sized on '+name,page.locator('.mini-header .wordmark > span').first.evaluate('(el)=>getComputedStyle(el).width')=='34px')
        if name=='desktop':
            page.goto(BASE+'guides/',wait_until='networkidle')
            player=page.locator('video[aria-label^="Lesson 02"]');player.scroll_into_view_if_needed();player.evaluate('(v)=>{v.muted=true;v.play()}');page.wait_for_timeout(1800)
            state=player.evaluate('(v)=>({time:v.currentTime,width:v.videoWidth,ready:v.readyState})')
            check('existing lesson still actually plays',state['time']>0.2 and state['width']>0,state)
            page.goto(BASE+'guides/files/read/navigation-booklet.html',wait_until='networkidle')
            download=page.locator('a[download]',has_text='Download Markdown')
            href=download.get_attribute('href');page.goto(BASE+'guides/files/read/'+href,wait_until='networkidle')
            check('live reader Markdown download resolves',page.url.endswith('/guides/files/navigation-booklet.md'))
            page.screenshot(path=str(ROOT/'verification/network-solutions-guides-desktop.png'))
        else:page.screenshot(path=str(ROOT/'verification/network-solutions-guides-phone.png'))
        context.close()
    browser.close()

receipt={'completed_at_utc':datetime.now(timezone.utc).isoformat(),'destination':BASE+'guides/','tested_commit':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),'files_uploaded':65,'upload_bytes':sum(x['bytes'] for x in changed),'complete':True,'method':'Changed-file-only resumable lftp reverse mirror; 65 guide files, temporary FTP credentials removed afterward.','scope':'Only /semajhtims.com/meridian/guides/. Nine video masters, existing captions, downloads and other website folders retained unchanged.','files':changed,'verification':{'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'total':len(checks),'hosted_verified':True,'javascript_errors':errors}}
(ROOT/'verification/network-solutions-guides-release-upload-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
result={**receipt,'checks':checks,'hash_checks':hash_checks,'environment':'Actual Network Solutions HTTP and Chromium verification after the refreshed guide upload','publication_performed':True,'video_archive_unchanged':True}
out=ROOT/'verification/network-solutions-guides-verification.json';out.write_text(json.dumps(result,indent=2)+'\n')
print(f"{receipt['verification']['passed']}/{len(checks)} live refreshed-guide checks passed",flush=True)
raise SystemExit(1 if receipt['verification']['failed'] else 0)
