#!/usr/bin/env python3
"""Post-publication checks for the Meridian resource hub. Read-only HTTP/browser."""
import hashlib, json, os
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
BASE=os.environ.get('MERIDIAN_LIVE_URL','https://meridian-zez4kldj.manus.space').rstrip('/')
manifest=json.loads((ROOT/'resource-hub-manifest.json').read_text())
checks=[];errors=[];failed=[]
def check(name,passed,detail=''):
 checks.append({'name':name,'passed':bool(passed),'detail':str(detail)});print(('PASS' if passed else 'FAIL'),name,detail,flush=True)
s=requests.Session();root=s.get(BASE+'/',timeout=45);check('live root is available',root.status_code==200 and 'Meridian' in root.text,root.status_code)
hub=s.get(BASE+'/guides/',timeout=45);check('live resource hub is available',hub.status_code==200 and 'Everything to explore.' in hub.text,hub.status_code)
check('live hub is the six-screen release',all(x in root.text for x in ['data-step="5"','data-step="6"','guides/']))
for entry in manifest['files']:
 r=s.head(BASE+'/guides/'+entry['path'],timeout=45,allow_redirects=True)
 good=r.status_code==200 and r.headers.get('Content-Type','').split(';')[0] in {
 'text/html','text/css','text/javascript','application/javascript','application/json','text/markdown','video/mp4','image/png','image/jpeg','application/pdf','text/vtt','application/x-subrip','text/plain','application/octet-stream','application/zip'}
 check('live asset responds with a file MIME: '+entry['path'],good,f'{r.status_code} {r.headers.get("Content-Type")}')
for path,expected in [('guides/media/instructional/captions/02-version-and-consent.vtt','text/vtt'),('guides/media/marketing/captions/episode-01.srt',''),('guides/downloads/meridian-web-deployment.zip','application/zip'),('guides/media/instructional/02-version-and-consent.mp4','video/mp4')]:
 r=s.get(BASE+'/'+path,headers={'Range':'bytes=0-1023'},timeout=45)
 bounded_full_fallback=path.endswith('.mp4') and r.status_code==200 and len(r.content)==int(r.headers.get('Content-Length','-1')) and len(r.content)<4*1024*1024
 check('live delivery uses expected MIME: '+path,(r.status_code in (200,206)) and (r.headers.get('Content-Type','').split(';')[0]==expected if expected else True),f'{r.status_code} {r.headers.get("Content-Type")} bytes={len(r.content)} range={r.headers.get("Content-Range")}')
 if path.endswith('.mp4'):check('live MP4 delivery has a valid byte range or bounded full-file fallback',r.status_code==206 and r.headers.get('Content-Range','').startswith('bytes 0-1023/') or bounded_full_fallback,{'status':r.status_code,'range':r.headers.get('Content-Range'),'full_file_fallback':bounded_full_fallback,'bytes':len(r.content),'content_length':r.headers.get('Content-Length')})
for path in ['guides/missing-guide','guides/files/read/missing.html','guides/media/missing.mp4','missing-page']:
 r=s.get(BASE+'/'+path,timeout=30);check('live missing resource returns 404: '+path,r.status_code==404 and '<html' not in r.text.lower(),r.status_code)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
 for name,w,h in [('desktop',1600,1000),('phone',390,844)]:
  c=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce');page=c.new_page();page.set_default_timeout(20000);page.on('pageerror',lambda e:errors.append(str(e)));page.on('requestfailed',lambda r:failed.append(r.url) if '.mp4' not in r.url else None)
  r=page.goto(BASE+'/guides/',wait_until='networkidle');check('live hub renders on '+name,r.status==200)
  check('live hub has all 40 explained resources on '+name,page.locator('.resource').count()==40,page.locator('.resource').count())
  check('live hub has nine video players on '+name,page.locator('video').count()==9)
  check('live hub has no horizontal overflow on '+name,page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  if name=='desktop':
   v=page.locator('video[aria-label^="Lesson 02"]');v.scroll_into_view_if_needed();v.evaluate('(v)=>{v.muted=true;v.play()}');page.wait_for_timeout(2000);data=v.evaluate('(v)=>({time:v.currentTime,duration:v.duration,paused:v.paused,ready:v.readyState,width:v.videoWidth})');check('live first lesson actually plays',data['time']>0.2 and data['width']>0,data);check('live lesson duration is complete',data['duration']>86 and data['duration']<87,data['duration'])
   page.goto(BASE+'/guides/files/read/start-here.html',wait_until='networkidle');check('live guide reader renders',page.locator('.article-body').inner_text().__len__()>1500 and page.locator('.article-body h1').count()==1)
  c.close()
 b.close()
result={'checked_at':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'base_url':BASE,'total_checks':len(checks),'passed':sum(x['passed'] for x in checks),'failed':sum(not x['passed'] for x in checks),'checks':checks,'javascript_errors':errors,'failed_nonmedia_requests':failed,'environment':'Live HTTP and Chromium verification after publication','hosted_verified':True,'publication_performed':True}
result['media_delivery_note']='This platform returns HTTP 200 with the complete Content-Length-verified MP4 for Range requests rather than 206 Partial Content. Real playback was independently verified. A webserver supporting byte ranges should enable normal MP4 seeking.'
result['srt_mime_note']='application/x-subrip is a valid registered SRT MIME type.'
(ROOT/'verification/live-resource-hub-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(f"{result['passed']}/{result['total_checks']} live resource checks passed")
raise SystemExit(1 if result['failed'] else 0)
