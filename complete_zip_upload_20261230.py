#!/usr/bin/env python3
"""Complete only the two deferred ZIPs with verified FTP appends; no host changes."""
from pathlib import Path
from ftplib import FTP
from io import BytesIO
from datetime import datetime, timezone
import json,hashlib,netrc,re,subprocess,time,signal,socket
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
    r=subprocess.run(['curl','--silent','--show-error','--max-time','90','--connect-timeout','15','--header','Range: bytes=0-0','--header','Accept-Encoding: identity','--dump-header',str(header),'--output','/dev/null','--write-out','%{http_code}',BASE+name+'?zip-size='+str(time.time_ns())],capture_output=True,text=True)
    try:total=int(re.search(r'^content-range: bytes 0-0/(\d+)\s*$',header.read_text(),re.M|re.I).group(1))
    except (ValueError,AttributeError,FileNotFoundError):
        try:
            text=header.read_text()
            total=int(re.search(r'^content-length: (\d+)\s*$',text,re.M|re.I).group(1)) if re.search(r'^HTTP/[^ ]+ 200\s*$',text,re.M) else -1
        except (ValueError,AttributeError,FileNotFoundError):total=-1
    finally:header.unlink(missing_ok=True);time.sleep(.4)
    if r.returncode or r.stdout.strip() not in ('200','206') or total<0:raise RuntimeError('Remote size unavailable: '+name+' '+r.stderr)
    return total

for name in state['zip_pending']:
    source=ROOT/'dist'/name;expected=source.stat().st_size
    local_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    prior_record=next((x for x in state['files'] if x['path']==name and x.get('https_sha256_verified') and x.get('bytes')==expected and x.get('sha256')==local_hash),None)
    if prior_record:
        print('FINAL_ZIP_ALREADY_VERIFIED',name,flush=True)
        state['zip_pending']=[n for n in state['zip_pending'] if n!=name];PENDING.write_text(json.dumps(state,indent=2)+'\n');continue
    current='/semajhtims.com/meridian'
    for part in source.parent.relative_to(ROOT/'dist').parts:
        active=FTP('semajhtims.com',timeout=25)
        try:
            active.login(creds[0],creds[2]);active.cwd(current);directory_target=current+'/'+part
            try:active.cwd(part)
            except Exception:
                try:active.mkd(directory_target)
                except Exception:
                    if part not in ('downloads',):raise
                active.cwd(directory_target)
            current=directory_target
        finally:
            try:active.quit()
            except Exception:active.close()
            active=None
    data=source.read_bytes()
    if expected==0:
        active=FTP('semajhtims.com',timeout=25)
        try:
            active.login(creds[0],creds[2]);active.cwd('/semajhtims.com/meridian/'+source.parent.relative_to(ROOT/'dist').as_posix())
            resp=active.sendcmd('EPSV');port=int(re.search(r'\|\|\|(\d+)\|',resp).group(1))
            connection=socket.create_connection((active.host,port),timeout=30)
            active.sendcmd('TYPE I');active.sendcmd('STOR '+source.name);connection.close();active.getresp()
        finally:
            try:active.quit()
            except Exception:active.close()
            active=None
    missing=state.get('remote_downloads_missing',[])
    replace=state.get('overwrite_at_start',False)
    known_size=state.get('remote_sizes',{}).get(name)
    start=0 if replace else (known_size if known_size is not None else (0 if name in missing else remote_size(name)));steps=[]
    if name in missing:print('REMOTE_DESTINATION_CONFIRMED_404',name,state.get('remote_downloads_missing_checked_at_utc'),flush=True)
    if start>expected:raise RuntimeError('Unexpected remote size '+name)
    if not name.startswith('downloads/') and not name.startswith('resources/downloads/'):raise RuntimeError('Out-of-scope ZIP')
    print('Completing',name,'remote',start,'source',expected,flush=True)
    while start<expected:
        chunk=data[start:start+10*1024*1024];target=start+len(chunk)
        for attempt in range(1,6):
            active=FTP('semajhtims.com',timeout=25);connection=None
            try:
                active.login(creds[0],creds[2]);current='/semajhtims.com/meridian';active.cwd(current)
                for part in source.parent.relative_to(ROOT/'dist').parts:
                    directory_target=current+'/'+part
                    try:active.cwd(part)
                    except Exception:
                        try:active.mkd(directory_target)
                        except Exception:
                            if part not in ('downloads',):raise
                        active.cwd(directory_target)
                    current=directory_target
                if not replace and name not in missing and name not in state.get('remote_sizes',{}) and remote_size(name)!=start:raise RuntimeError('Unexpected remote size before append')
                resp=active.sendcmd('EPSV');port=int(re.search(r'\|\|\|(\d+)\|',resp).group(1))
                connection=socket.create_connection((active.host,port),timeout=30)
                active.sendcmd('TYPE I');active.sendcmd(('STOR ' if replace and attempt==1 else 'APPE ')+Path(name).name)
                connection.sendall(chunk);connection.close();connection=None;active.getresp();break
            except Exception as error:
                print('ZIP_APPEND_RETRY',name,start,attempt,type(error).__name__,str(error),flush=True)
                if connection is not None:
                    try:connection.close()
                    except Exception:pass
                if attempt==5:raise
                time.sleep(5)
                if remote_size(name)==target:break
                time.sleep(20*attempt)
            finally:
                try:active.quit()
                except Exception:active.close()
                active=None
        append_target=start+len(chunk)
        actual=remote_size(name)
        if actual!=append_target:raise RuntimeError(f'Append size not verified: {name} {actual} != {append_target}')
        steps.append({'offset':start,'bytes_appended':len(chunk),'remote_verified_bytes':append_target,'checked_at_utc':datetime.now(timezone.utc).isoformat()})
        print('APPEND_VERIFIED',name,append_target,'/',expected,flush=True);start=append_target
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
OUT.write_text(json.dumps({'date':'2026-12-30','files':records,'complete':not state['zip_pending'],'scope':'Only the deferred reviewed Meridian downloads; host/security configuration untouched'},indent=2)+'\n')
print('ZIP completion finished; pending:',state['zip_pending'],flush=True)
