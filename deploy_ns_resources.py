#!/usr/bin/env python3
"""Upload the reviewed static export to the existing semajhtims.com/meridian folder.
Credentials come from a mode-0600 netrc file, never command arguments or source.
Read-only local files; one bounded remote folder. No publication elsewhere.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import quote
import hashlib, json, os, subprocess, time

ROOT = Path('/home/ubuntu/meridian')
DIST = ROOT / 'dist'
RECEIPT = ROOT / 'verification/network-solutions-resource-release-upload.json'
BASE = 'ftp://semajhtims.com/semajhtims.com/meridian'
NETRC = Path(os.environ['MERIDIAN_FTP_NETRC'])
files = sorted(p for p in DIST.rglob('*') if p.is_file())
MAX_BYTES=int(os.environ.get('MERIDIAN_MAX_BYTES','999999999'))
files=[p for p in files if p.stat().st_size <= MAX_BYTES]
u,pw=Path('/tmp/.meridian-ns-credentials').read_text().splitlines()
from ftplib import FTP
control=FTP('semajhtims.com',timeout=45)
control.login(u,pw)
control.voidcmd('TYPE I')
assert 0 < len(files) <= 200, len(files)
assert (DIST/'guides/index.html').is_file()
assert all(p.stat().st_size < 32*1024*1024 for p in files)

# The FTP host requires an explicit MKD per level; curl --ftp-create-dirs
# is not honored for every new nested path. Scope: Meridian folder only.
directories = sorted({parent.as_posix() for p in files for parent in p.relative_to(DIST).parents if parent.as_posix() != '.'}, key=lambda x: (x.count('/'), x))
for directory in directories:
    path = 'semajhtims.com/meridian/' + directory
    try:
        control.mkd(path)
        print('Created directory:', directory, flush=True)
    except Exception as exc:
        if not ('exist' in str(exc).lower() or str(exc).startswith('550')):
            raise

def upload(p):
    relative = p.relative_to(DIST).as_posix()
    remote = quote(relative)
    expected = p.stat().st_size
    try:
        remote_size=control.size('semajhtims.com/meridian/'+relative)
    except Exception:
        remote_size=None
    if remote_size == expected:
        return {'path': relative, 'bytes': expected,
                'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                'attempts': 0, 'size_verified': True}
    for attempt in range(1, 4):
        result = subprocess.run([
            'curl', '--silent', '--show-error', '--fail', '--netrc-file', str(NETRC),
            '--disable-epsv', '--disable-eprt', '--ftp-pasv', '--ftp-create-dirs',
            '--connect-timeout', '30', '--max-time', '1200', '--upload-file', str(p),
            BASE + '/' + remote,
        ], capture_output=True, text=True)
        if result.returncode == 0:
            remote_size=control.size('semajhtims.com/meridian/'+relative)
            if remote_size != expected:
                raise RuntimeError(f'Remote byte count mismatch: {relative}: {remote_size} != {expected}')
            return {'path': relative, 'bytes': expected,
                    'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                    'attempts': attempt, 'size_verified': True}
        error = result.stderr.strip()
        # Never retain FTP credentials if curl echoes a rejected request URL.
        if '@' in error:
            error = 'FTP transfer failed (credential-bearing detail withheld)'
        print(f'RETRY {relative} attempt {attempt}: {error}', flush=True)
        time.sleep(attempt * 2)
    raise RuntimeError(f'Upload failed after 3 attempts: {relative}')

started = datetime.now(timezone.utc)
print(f'Uploading {len(files)} reviewed files to /semajhtims.com/meridian/', flush=True)
uploaded = []
failed = []
with ThreadPoolExecutor(max_workers=1) as pool:
    for number, p in enumerate(files, 1):
        try:
            uploaded.append(upload(p))
        except Exception as exc:
            failed.append({'path':p.relative_to(DIST).as_posix(),'error':str(exc)})
            print(f'FAILED {p.relative_to(DIST)}: {exc}', flush=True)
        if number % 3 == 0 or number == len(files):
            print(f'Processed {number}/{len(files)} files; {len(failed)} failed', flush=True)
control.quit()
receipt = {
    'destination': 'https://semajhtims.com/meridian/',
    'method': 'Passive FTP, curl transfer with EPSV/EPRT disabled; known working with iPage',
    'started_at_utc': started.isoformat(),
    'completed_at_utc': datetime.now(timezone.utc).isoformat(),
    'files_uploaded': len(uploaded),
    'failed': failed,
    'complete': not failed,
    'scope': 'Only /semajhtims.com/meridian/. Existing unrelated site content unchanged.',
    'files': uploaded,
}
RECEIPT.write_text(json.dumps(receipt, indent=2) + '\n')
print(f'Uploaded {len(uploaded)} files; {len(failed)} failed. Receipt: {RECEIPT}', flush=True)
if failed:
    raise SystemExit(1)
