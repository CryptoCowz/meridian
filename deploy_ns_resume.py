#!/usr/bin/env python3
"""Resume the reviewed Meridian release using a fresh FTP control connection per file."""
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote
import hashlib, json, os, subprocess, time
from ftplib import FTP

ROOT = Path('/home/ubuntu/meridian')
DIST = ROOT / 'dist'
CREDENTIALS = Path('/tmp/.meridian-ns-credentials')
RECEIPT = ROOT / 'verification/network-solutions-resource-release-upload.json'
BASE = 'ftp://semajhtims.com/semajhtims.com/meridian'
NETRC = Path(os.environ['MERIDIAN_FTP_NETRC'])
username, password = CREDENTIALS.read_text().splitlines()

def connection():
    control = FTP('semajhtims.com', timeout=25)
    control.login(username, password)
    control.voidcmd('TYPE I')
    return control

def remote_size(relative):
    control = None
    try:
        control = connection()
        return control.size('semajhtims.com/meridian/' + relative)
    except Exception:
        return None
    finally:
        if control:
            try:
                control.quit()
            except Exception:
                control.close()

files = sorted(p for p in DIST.rglob('*') if p.is_file())
completed = []
failed = []
started = datetime.now(timezone.utc)
print(f'Resuming {len(files)} reviewed files; fresh control connection per file', flush=True)
for number, p in enumerate(files, 1):
    relative = p.relative_to(DIST).as_posix()
    expected = p.stat().st_size
    if remote_size(relative) == expected:
        completed.append({'path': relative, 'bytes': expected, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'attempts': 0, 'size_verified': True})
    else:
        for attempt in range(1, 5):
            timeout = 300 if expected < 1024 * 1024 else 1200
            result = subprocess.run([
                'curl', '--silent', '--show-error', '--fail', '--netrc-file', str(NETRC),
                '--disable-epsv', '--disable-eprt', '--ftp-pasv', '--ftp-create-dirs',
                '--connect-timeout', '25', '--max-time', str(timeout),
                '--speed-time', '90', '--speed-limit', '1024',
                '--upload-file', str(p), BASE + '/' + quote(relative),
            ], capture_output=True, text=True)
            if result.returncode == 0 and remote_size(relative) == expected:
                completed.append({'path': relative, 'bytes': expected, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'attempts': attempt, 'size_verified': True})
                break
            error = result.stderr.strip()
            if '@' in error:
                error = 'FTP transfer failed (credential-bearing detail withheld)'
            print(f'RETRY {relative} attempt {attempt}: {error or "remote size not yet verified"}', flush=True)
            time.sleep(attempt * 2)
        else:
            failed.append({'path': relative, 'error': 'Upload not remotely verified after 4 attempts'})
            print('FAILED ' + relative, flush=True)
    if number % 3 == 0 or number == len(files):
        print(f'Processed {number}/{len(files)} files; {len(failed)} failed', flush=True)
    RECEIPT.write_text(json.dumps({
        'destination': 'https://semajhtims.com/meridian/', 'started_at_utc': started.isoformat(),
        'completed_at_utc': datetime.now(timezone.utc).isoformat(), 'files_uploaded': len(completed),
        'failed': failed, 'complete': not failed and number == len(files), 'files': completed,
        'method': 'Fresh passive FTP control connection per transfer; size verified remotely',
        'scope': 'Only /semajhtims.com/meridian/. Existing unrelated site content unchanged.',
    }, indent=2) + '\n')
print(f'Upload verified: {len(completed)} files; {len(failed)} failed. Receipt: {RECEIPT}', flush=True)
raise SystemExit(1 if failed else 0)
