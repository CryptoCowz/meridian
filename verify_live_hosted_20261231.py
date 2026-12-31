#!/usr/bin/env python3
"""Paced hosted verification of the reviewed Meridian export; no host changes."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib, json, re, subprocess, tempfile, time
ROOT=Path(__file__).resolve().parent
DIST=ROOT/'dist'
BASE='https://semajhtims.com/meridian/'
OUT=ROOT/'verification/network-solutions-public-release-verification-20261231.json'
prior=json.loads((ROOT/'verification/network-solutions-public-release-verification-20261227.json').read_text())
previous={x['path']:x for x in prior['files']}
local={p.relative_to(DIST).as_posix():p for p in sorted(DIST.rglob('*')) if p.is_file()}
hashes={n:hashlib.sha256(p.read_bytes()).hexdigest() for n,p in local.items()}
changed=[n for n in local if previous.get(n,{}).get('sha256') != hashes[n] and n != 'build_benchmark.py']
checks=[];assets=[]
def fetch(name,*args,**kw):
 for attempt in range(1,6):
  body,row,error=fetch_once(name,*args,**kw)
  if row.get('http_status')==465 or row.get('curl_exit')==28:
   print('HOST_COOLDOWN_HTTP',name,row.get('http_status'),attempt,flush=True);time.sleep(300)
  else:return body,row,error
 raise RuntimeError('Hosted request did not recover: '+name)

def fetch_large(name):
    return fetch(name,['Range: bytes=0-'+str(local[name].stat().st_size-1),'Accept-Encoding: identity'],max_time=180)
def check(name,passed,detail=''):
 checks.append({'name':name,'passed':bool(passed),'detail':detail});print(('PASS ' if passed else 'FAIL ')+name+' '+str(detail),flush=True)
def fetch_once(name,headers=None,max_time=600):
 start=datetime.now(timezone.utc)
 with tempfile.TemporaryDirectory(prefix='meridian-host-verify-') as tmp:
  head=Path(tmp)/'headers';bodypath=Path(tmp)/'body'
  r=subprocess.run(['curl','--silent','--show-error','--max-time',str(max_time),'--connect-timeout','25','--dump-header',str(head),'--output',str(bodypath),'--write-out','%{json}']+sum([['-H',h] for h in (headers or [])],[])+[BASE+quote(name)+'?release=20261230'],capture_output=True)
  meta=r.stdout;info=json.loads(meta) if meta.startswith(b'{') else {};body=bodypath.read_bytes() if bodypath.exists() else b''
  raw=head.read_text(errors='replace') if head.exists() else ''
  cr=re.search(r'^Content-Range:\s*(.+)$',raw,re.M|re.I)
  row={'path':name,'checked_at_utc':start.isoformat(),'http_status':info.get('http_code'),'content_type':info.get('content_type'),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'time_seconds':info.get('time_total'),'curl_exit':r.returncode,'content_range':cr.group(1).strip() if cr else None}
 time.sleep(.65);return body,row,r.stderr.decode(errors='replace')
assets=[fetch_large(n) if local[n].stat().st_size>4*1024*1024 and (n.endswith('.mp4') or n.endswith('.zip')) else fetch(n) for n in changed]
for body,row,error in assets:
 p=local[row['path']]
 range_ok = row['http_status']==200 or row['http_status']==206 and row['content_range']=='bytes 0-'+str(row['bytes']-1)+'/'+str(row['bytes'])
 check('changed/new asset exact SHA-256: '+row['path'],row['curl_exit']==0 and row['http_status'] in (200,206) and range_ok and row['sha256']==hashes[row['path']],row)
for n in local:
 if n.endswith('.mp4'):
  body,row,error=fetch(n,['Range: bytes=0-1023','Accept-Encoding: identity'],max_time=120)
  row['expected_total_bytes']=local[n].stat().st_size
  check('public MP4 HTTP 206/1024-byte range: '+n,row['curl_exit']==0 and row['http_status']==206 and row['bytes']==1024 and row['content_type']=='video/mp4' and row['content_range']==f"bytes 0-1023/{row['expected_total_bytes']}",row)
  assets.append((b'',row,error))
for label,glob in [('captions',list(Path('media/marketing/mission-readiness/captions').glob('*.vtt'))),('transcripts',list(Path('media/marketing/mission-readiness/captions').glob('*-transcript.md'))),('infographics',list(Path('media/marketing/mission-readiness/infographics').glob('*.png'))),('toolkit Markdown',list(Path('marketing/toolkit').glob('*.md')))]:
 for n in sorted(x.as_posix() for x in glob):
  body,row,error=fetch(n);assets.append((b'',row,error));check('public '+label+' exact SHA-256: '+n,row['curl_exit']==0 and row['http_status']==200 and row['sha256']==hashes[n],row)
pages={}
for n in ['index.html','marketing/index.html','marketing/toolkit/index.html','resources/index.html','LICENSE']:
 body,row,error=fetch(n);assets.append((b'',row,error));check('public page/license exact SHA-256: '+n,row['curl_exit']==0 and row['http_status']==200 and row['sha256']==hashes[n],row);pages[n]=body.decode(errors='replace')
for n in ['marketing/index.html','marketing/toolkit/index.html']:
 canon=re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"',pages[n])
 local_canon=re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"',(DIST/n).read_text())
 check('public canonical metadata: '+n,canon.group(1)==local_canon.group(1) if canon and local_canon else canon is None and local_canon is None,canon.group(1) if canon else 'No canonical authored in source or export')
for route in ['this-route-does-not-exist-20261230/','marketing/this-route-does-not-exist-20261230/']:
 body,row,error=fetch(route,max_time=60);assets.append((b'',row,error));check('unknown route returns 404: '+route,row['http_status']==404,row)
result={'date':'2026-12-30','base_url':BASE,'source_commit':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),'started_at_utc':datetime.now(timezone.utc).isoformat(),'changed_new_files':len(changed),'all_exported_files':len(local),'asset_results':[r for _,r,_ in assets],'total':len(checks),'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks),'checks':checks,'complete':all(c['passed'] for c in checks),'synthetic_local_only':False,'scope':'Public HTTPS Meridian routes/assets only; no hosting/security settings changed.'}
OUT.write_text(json.dumps(result,indent=2)+'\n')
print(f"Hosted verification: {result['passed']}/{result['total']}; changed/new {len(changed)}",flush=True)
raise SystemExit(0 if result['complete'] else 1)
