#!/usr/bin/env python3
"""Verify every public Meridian file by byte count and SHA-256, without credentials."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib, json, time
import requests

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
BASE = 'https://semajhtims.com/meridian/'
files = sorted(p for p in DIST.rglob('*') if p.is_file())
results = []

def verify(path):
    relative = path.relative_to(DIST).as_posix()
    expected = path.read_bytes()
    expected_hash = hashlib.sha256(expected).hexdigest()
    session = requests.Session()
    session.headers.update({'User-Agent': 'curl/8.5.0', 'Cache-Control': 'no-cache'})
    status = None
    for attempt in range(5):
        try:
            response = session.get(BASE + relative + '?release-check=20261225-1235', timeout=90)
            status = response.status_code
            if status in (200, 429, 465) or status >= 500:
                if status != 200:
                    time.sleep(2 * (attempt + 1))
                    continue
            actual_hash = hashlib.sha256(response.content).hexdigest()
            return {'path': relative, 'status': status, 'bytes': len(response.content), 'expected_bytes': len(expected), 'sha256': actual_hash, 'expected_sha256': expected_hash, 'passed': status == 200 and actual_hash == expected_hash}
        except requests.RequestException as exc:
            time.sleep(2 * (attempt + 1))
            last_error = type(exc).__name__
    return {'path': relative, 'status': status, 'error': locals().get('last_error', 'HTTP blocking response'), 'passed': False}

started = datetime.now(timezone.utc)
with ThreadPoolExecutor(max_workers=4) as pool:
    futures = [pool.submit(verify, path) for path in files]
    for number, future in enumerate(as_completed(futures), 1):
        result = future.result()
        results.append(result)
        if not result['passed']:
            print('FAIL', result['path'], result.get('status'), result.get('error', 'hash mismatch'), flush=True)
        if number % 10 == 0 or number == len(files):
            print(f'Checked {number}/{len(files)} files; {sum(not x["passed"] for x in results)} failed', flush=True)

results.sort(key=lambda x: x['path'])
summary = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'started_at_utc': started.isoformat(), 'base_url': BASE, 'total_files': len(files), 'passed_files': sum(x['passed'] for x in results), 'failed_files': sum(not x['passed'] for x in results), 'all_release_bytes_verified': all(x['passed'] for x in results), 'method': 'Public HTTPS GET for every exported file; exact byte count and SHA-256 comparison; cache-busted read-only requests', 'files': results}
out = ROOT / 'verification/network-solutions-public-release-verification.json'
out.write_text(json.dumps(summary, indent=2) + '\n')
print(f"{summary['passed_files']}/{summary['total_files']} public files match the release byte-for-byte. {out}", flush=True)
raise SystemExit(1 if summary['failed_files'] else 0)
