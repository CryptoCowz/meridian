#!/usr/bin/env python3
"""Complete only the two deferred ZIPs with verified FTP appends; no host changes."""
from pathlib import Path
from ftplib import FTP
from io import BytesIO
from datetime import datetime, timezone
import json,hashlib,netrc,re,subprocess,time,signal
ROOT=Path(__file__).resolve().parent
BASE='https://semajhtims.com/meridian/'
active=None
NETRC=Path('/tmp/.meridian-ns-netrc-20261230')
PENDING=ROOT/'verification/release-zip-pending-20261230.json'
OUT=ROOT/'verification/browser-zip-append-repair-20261230.json'
creds=netrc.netrc(str(NETRC)).authenticators('semajhtims.com')
state=json.loads(PENDING.read_text());records=[]

def _shutdown(signum,frame):
    if active is not None:
        try:active.close()
        except Exception:pass
    raise SystemExit(128+signum)
signal.signal(signal.SIGTERM,_shutdown);signal.signal(signal.SIGINT,_shutdown)

def remote_size(name):
    header=Path('/tmp/meridian-zip-repair-size-headers')
    r=subprocess.run(['curl','--silent','--show-error','--max-time','30','--connect-timeout','15','--header','Range: bytes=0-0','--header','Accept-Encoding: identity','--dump-header',str(header),'--output','/dev/null','--write-out','%{http_code}',BASE+name+'?zip-size='+str(time.time_ns())],capture_output=True,text=True)
    try:total=int(re.search(r'^content-range: bytes 0-0/(\d+)\s*$',header.read_text(),re.M|re.I).group(1))
    except (ValueError,AttributeError,FileNotFoundError):total=-1
    finally:header.unlink(missing_ok=True);time.sleep(.4)
    if r.returncode or r.stdout.strip()!='206':raise RuntimeError('Remote size unavailable: '+name+' '+r.stderr)
    return total

for name in state['zip_pending']:
    source=ROOT/'dist'/name;data=source.read_bytes();expected=len(data);start=remote_size(name);steps=[]
    if start>expected:raise RuntimeError('Unexpected remote size '+name)
    if not name.startswith('downloads/'):raise RuntimeError('Out-of-scope ZIP')
    print('Completing',name,'remote',start,'source',expected,flush=True)
    while start<expected:
        chunk=data[start:start+10*1024*1024];target=start+len(chunk)
        active=FTP('semajhtims.com',timeout=25)
        try:
            active.login(creds[0],creds[2]);active.set_pasv(True);active.voidcmd('TYPE I');active.cwd('/semajhtims.com/meridian/downloads');active.storbinary('APPE '+Path(name).name,BytesIO(chunk),blocksize=262144)
        finally:
            try:active.quit()
            except Exception:active.close()
            active=None
        actual=remote_size(name)
        if actual!=target:raise RuntimeError(f'Append size not verified: {name} {actual} != {target}')
        steps.append({'offset':start,'bytes_appended':len(chunk),'remote_verified_bytes':target,'checked_at_utc':datetime.now(timezone.utc).isoformat()})
        print('APPEND_VERIFIED',name,target,'/',expected,flush=True);start=target
    destination=Path('/tmp')/('meridian-zip-final-check-'+Path(name).name)
    r=subprocess.run(['curl','--silent','--show-error','--fail','--max-time','900','--connect-timeout','25','--output',str(destination),BASE+name+'?zip-final='+str(time.time_ns())],capture_output=True,text=True)
    body=destination.read_bytes() if destination.is_file() else b'';digest=hashlib.sha256(body).hexdigest();matches=r.returncode==0 and body==data
    record={'path':name,'remote_bytes_before':remote_size(name) if start!=expected else expected,'bytes':expected,'sha256':digest,'expected_sha256':hashlib.sha256(data).hexdigest(),'exact_https_verified':matches,'method':'Scoped FTP APPE in 10 MiB chunks; remote size checks after every append; final exact HTTPS SHA-256','steps':steps,'checked_at_utc':datetime.now(timezone.utc).isoformat()}
    print('FINAL_ZIP',name,'MATCH',matches,flush=True)
    destination.unlink(missing_ok=True)
    if not matches:raise RuntimeError('Final ZIP identity not verified: '+name)
    records.append(record);state['zip_pending']=[n for n in state['zip_pending'] if n!=name]
    state['files'].append({'path':name,'bytes':expected,'sha256':digest,'attempts':1,'ftp_sha256_verified':False,'https_sha256_verified':True,'already_published':False,'chunked_ftp_appends':True})
    PENDING.write_text(json.dumps(state,indent=2)+'\n')
OUT.write_text(json.dumps({'date':'2026-12-30','files':records,'complete':not state['zip_pending'],'scope':'Only two reviewed Meridian downloads; host/security configuration untouched'},indent=2)+'\n')
print('ZIP completion finished; pending:',state['zip_pending'],flush=True)
