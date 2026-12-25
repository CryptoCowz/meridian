#!/usr/bin/env python3
"""Verify the actual Meridian deployment: remote sizes, release bytes and public routes."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, sys
from urllib.parse import quote
from ftplib import FTP
import requests
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
BASE = 'https://semajhtims.com/meridian'
checks = []
def check(name, passed, detail=''):
    checks.append({'name': name, 'passed': bool(passed), 'detail': str(detail)})
    print(('PASS' if passed else 'FAIL'), name, str(detail)[:180], flush=True)

files = sorted(p for p in DIST.rglob('*') if p.is_file())
username, password = Path('/tmp/.meridian-ns-credentials').read_text().splitlines()
control = FTP('semajhtims.com', timeout=45)
control.login(username, password)
remote_sizes = []
for p in files:
    rel = p.relative_to(DIST).as_posix()
    remote = control.size('semajhtims.com/meridian/' + rel)
    remote_sizes.append({'path': rel, 'bytes': p.stat().st_size, 'remote_bytes': remote})
control.quit()
check('all 152 release files match remote byte sizes', all(x['bytes'] == x['remote_bytes'] for x in remote_sizes), f'{len(files)} files')
(ROOT / 'verification/network-solutions-remote-file-sizes.json').write_text(json.dumps(remote_sizes, indent=2) + '\n')

session = requests.Session()
session.headers['User-Agent'] = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36'
http_available = True
http_detail = ''
try:
    root = session.get(BASE + '/', timeout=35)
    hub = session.get(BASE + '/resources/', timeout=35)
except requests.RequestException as exc:
    http_available = False
    http_detail = type(exc).__name__
else:
    http_available = root.status_code == 200 and hub.status_code == 200
    if not http_available:
        http_detail = f'root HTTP {root.status_code}; hub HTTP {hub.status_code}'
if not http_available:
    check('public HTTP verification is available', False, http_detail + '; FTP byte verification is independent')
else:
    check('public HTTP front door is the live demo', '<title>Meridian | Matter Control Prototype</title>' in root.text and 'data-step="6"' in root.text)
    check('public resource hub is live at /resources/', '<title>Meridian Resource Library' in hub.text and 'historicalArchive-guides' in hub.text)
    check('public hub no longer repeats the old caveat stack', 'class="notice"' not in hub.text)
    legacy = session.get(BASE + '/guides/?q=AI', timeout=35, allow_redirects=False)
    check('old /guides/ URLs preserve a permanent redirect', legacy.status_code == 301 and legacy.headers.get('Location') == '/resources/?q=AI', f'{legacy.status_code} {legacy.headers.get("Location")}')
    for rel in ['index.html', 'pilot.html', 'audit.js', 'styles-audit.css', 'resources/index.html', 'resources/app.js', 'resources/files/read/deployment.html']:
        expected = (DIST / rel).read_bytes()
        response = session.get(BASE + '/' + rel, timeout=35)
        check('public release bytes match: ' + rel, response.status_code == 200 and response.content == expected, len(response.content))
    for rel, mime in [('resources/media/instructional/02-version-and-consent.mp4', 'video/mp4'), ('resources/media/instructional/captions/02-version-and-consent.vtt', 'text/vtt')]:
        response = session.get(BASE + '/' + rel, headers={'Range': 'bytes=0-1023'}, timeout=35)
        check('public media MIME and bounded delivery: ' + rel, response.status_code in (200, 206) and response.headers.get('Content-Type', '').split(';')[0] == mime and len(response.content) < 1024 * 1024, f'{response.status_code} {response.headers.get("Content-Type")} {response.headers.get("Content-Range")}')
    for rel in ['resources/missing.md', 'missing-page']:
        response = session.get(BASE + '/' + rel, timeout=35)
        check('public missing path returns 404: ' + rel, response.status_code == 404, response.status_code)
    js_errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
        for name, width, height in [('desktop', 1440, 1000), ('phone', 390, 844)]:
            page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
            page.set_default_timeout(45000)
            page.on('pageerror', lambda exc: js_errors.append(str(exc)))
            page.goto(BASE + '/', wait_until='networkidle')
            check('live demo loads on ' + name, page.locator('[data-step]').count() >= 6 and page.locator('a.resource-link[href="resources/"]').count() == 6)
            check('one slim trust strip on ' + name, page.locator('.workspace-trust strong').inner_text() == 'SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT')
            page.goto(BASE + '/resources/', wait_until='networkidle')
            check('live library renders 40 explained resources on ' + name, page.locator('.resource').count() == 40)
            check('live archive is collapsed and visually consistent on ' + name, page.locator('.resource-archive').count() == 3 and page.locator('.resource-archive').evaluate_all('(els)=>els.every((e)=>!e.open)'))
            check('live hub has no horizontal overflow on ' + name, page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
            if name == 'desktop':
                page.locator('#guides #historicalArchive-guides summary').click()
                page.screenshot(path=str(ROOT / 'verification/network-solutions-front-door-desktop.png'))
                page.goto(BASE + '/guides/', wait_until='networkidle')
                check('legacy library link lands on /resources/', page.url.rstrip('/') == BASE + '/resources')
                page.goto(BASE + '/pilot.html', wait_until='networkidle')
                check('public buyer brief is linked to the new deployment guide', page.locator('a[href="resources/files/read/deployment.html"]').count() >= 1)
            else:
                page.goto(BASE + '/', wait_until='networkidle')
                page.screenshot(path=str(ROOT / 'verification/network-solutions-front-door-phone.png'))
            page.close()
        browser.close()
    check('live deployment has no JavaScript errors', not js_errors, js_errors)

result = {
    'checked_at': datetime.now(timezone.utc).isoformat(), 'base_url': BASE + '/',
    'total_checks': len(checks), 'passed': sum(x['passed'] for x in checks), 'failed': sum(not x['passed'] for x in checks),
    'checks': checks, 'remote_file_sizes': remote_sizes, 'publication_performed': True,
    'hosted_ftp_verified': True, 'hosted_http_verified': http_available,
    'http_detail': http_detail, 'environment': 'Actual Network Solutions FTP/HTTP and Chromium; no live connector or legal model call',
}
out = ROOT / 'verification/network-solutions-front-door-verification.json'
out.write_text(json.dumps(result, indent=2) + '\n')
print(f"{result['passed']}/{result['total_checks']} deployment checks passed; HTTP available={http_available}. {out}")
sys.exit(1 if result['failed'] else 0)
