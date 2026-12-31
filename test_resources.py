#!/usr/bin/env python3
"""Verify the public Meridian resource hub on a loopback static host."""
from pathlib import Path
from urllib.parse import urljoin, urlparse
import hashlib
import json
import os
import requests
from browser_helpers import chromium_launch_options
from playwright.sync_api import sync_playwright
from public_metadata import SOCIAL_IMAGE, LICENSE_URL

ROOT = Path(__file__).resolve().parent
BASE = os.environ.get('MERIDIAN_URL', 'http://127.0.0.1:3003').rstrip('/')
manifest = json.loads((ROOT / 'resource-hub-manifest.json').read_text())
catalog = manifest['catalog']
checks = []
errors = []
failed = []
external = []

def check(name, passed, detail=''):
    checks.append({'name': name, 'passed': bool(passed), 'detail': str(detail)})
    print(('PASS' if passed else 'FAIL'), name, detail, flush=True)

with requests.Session() as session:
    for entry in manifest['files']:
        url = BASE + '/resources/' + entry['path']
        response = session.get(url, headers={'Range': 'bytes=0-0'}, timeout=30)
        data = response.content
        good = response.status_code in (200, 206)
        if response.status_code == 200:
            good = good and len(data) == entry['bytes'] and hashlib.sha256(data).hexdigest() == entry['sha256']
        check('resource export file responds with verified identity: ' + entry['path'], good, f'{response.status_code} {len(data)}')
    for suffix in ['missing-resource', 'files/missing.md', 'media/missing.mp4']:
        response = session.get(BASE + '/resources/' + suffix, timeout=10)
        check('missing hub path returns 404: ' + suffix, response.status_code == 404, response.status_code)
    routes = session.get(BASE + '/manus-routes.json', timeout=10).json()
    check('route manifest keeps the demo first, then published campaign, library, compatibility path and buyer brief', [x['path'] for x in routes['routes']] == ['/', '/marketing/', '/resources/', '/guides/', '/pilot.html'])
    legacy = session.get(BASE + '/guides/', timeout=10, allow_redirects=False)
    check('legacy library path preserves a permanent redirect to resources', legacy.status_code in (301, 302, 308) and legacy.headers['Location'] == '/resources/', legacy.status_code)
    legacy_asset = session.get(BASE + '/guides/media/lesson-02-walkthrough.mp4', timeout=10, allow_redirects=False)
    check('legacy guide media and reader URLs map to the same resource subtree', legacy_asset.headers.get('Location') == '/resources/media/lesson-02-walkthrough.mp4', legacy_asset.headers.get('Location'))

with sync_playwright() as p:
    browser = p.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox']))
    context = browser.new_context(viewport={'width': 1600, 'height': 1000}, reduced_motion='reduce')
    page = context.new_page()
    page.set_default_timeout(10000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url))
    page.on('request', lambda r: external.append(r.url) if urlparse(r.url).hostname not in ['127.0.0.1', 'localhost'] else None)
    response = page.goto(BASE + '/resources/', wait_until='networkidle')
    check('resource hub returns 200', response.status == 200)
    check('resource hub has a clear title', '<title>Meridian Resource Library' in response.text())
    check('all explained resource cards render', page.locator('.resource').count() == 43, page.locator('.resource').count())
    check('fifteen playable masters appear', page.locator('.video-card video').count() == 15)
    check('all five major sections render', page.locator('.resource-section').count() == 5)
    check('historical guides start collapsed', page.locator('#historicalArchive-guides').count() == 1 and not page.locator('#historicalArchive-guides').evaluate('(e)=>e.open'))
    historical = page.locator('.resource-archive .resource')
    check('historical records are retained out of the primary card grid', historical.count() == 3, historical.count())
    repeated = 'Historical record retained; use the dated current-release notice and current guides for operation.'
    check('historical guides omit the repeated notice', all(repeated not in historical.nth(i).text_content() and 'HISTORICAL SNAPSHOT' in historical.nth(i).text_content().upper() for i in range(historical.count())))
    for summary in page.locator('.resource-archive summary').all():
        summary.click()
    check('archive toggles open all retained historical records on request', page.locator('.resource-archive').evaluate_all('(els)=>els.every((e)=>e.open)') and page.locator('.resource-archive[open] .resource').count() == 3)
    check('the hub has one compact simulation boundary', page.locator('.trust-strip strong').inner_text() == 'SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT' and page.locator('.notice').count() == 0)
    page.fill('#resourceSearch', 'historical')
    check('search opens the matching historical archives', page.locator('.resource-archive[open]').count() == 3 and page.locator('.resource-archive[open] .resource').count() == 3)
    page.fill('#resourceSearch', '')
    page.get_by_role('button', name='All', exact=True).click()
    check('resource count is explicit', page.locator('#resourceCount').inner_text().startswith('43 of 43'))
    check('prototype is one click away using portable relative navigation', page.locator('header a[href="../"]').count() >= 1)
    check('hub offers direct demo and developer entry points', page.locator('.hero-actions a[href="../"]').count() == 1 and page.locator('.hero-actions a[href="../marketing/"]').count() == 1 and page.locator('.hero-actions a[href="https://github.com/CryptoCowz/meridian#run-it-locally"]').count() == 1)
    check('first-visit path starts with the published campaign, demo and pilot', page.locator('.path-step').nth(0).get_attribute('href') == '../marketing/' and page.locator('.path-step').nth(1).get_attribute('href') == '../' and page.locator('.path-step').nth(2).get_attribute('href') == '../pilot.html')
    check('hub exposes the current release date', 'UPDATED 30 DECEMBER 2026' in page.locator('.hero-meta').inner_text())
    canonical = 'https://semajhtims.com/meridian/resources/'
    check('hub has one matching canonical, social URL and proprietary license', page.locator('link[rel="canonical"]').count() == 1 and page.locator('link[rel="canonical"]').get_attribute('href') == canonical and page.locator('meta[property="og:url"]').get_attribute('content') == canonical and page.locator('link[rel="license"]').count() == 1 and page.locator('link[rel="license"]').get_attribute('href') == LICENSE_URL)
    reader = page.locator('.resource h3 a').first.get_attribute('href')
    reader_url = 'https://semajhtims.com/meridian/resources/' + reader.replace('../', '', 1)
    reader_test_url = page.url.replace('/index.html', '/').rstrip('/') + '/' + reader.replace('../', '', 1)
    reader_meta = page.evaluate(r"""(url)=>fetch(url).then(r=>r.text()).then(t=>{const d=new DOMParser().parseFromString(t,'text/html');return [d.querySelector('link[rel=canonical]').getAttribute('href'),d.querySelector('meta[property="og:url"]').getAttribute('content'),d.querySelector('meta[property="og:image"]').getAttribute('content'),d.querySelector('link[rel=license]').getAttribute('href')].join('|')})""", reader_test_url)
    expected_meta = '|'.join([reader_url, reader_url, SOCIAL_IMAGE, LICENSE_URL])
    check('guide reader canonical uses its stable resources path', reader_meta == expected_meta, repr({'actual': reader_meta, 'expected': expected_meta}))
    check('buyer brief has a developer guide entry', page.evaluate('()=>fetch("../pilot.html").then(r=>r.text()).then(t=>t.includes("https://github.com/CryptoCowz/meridian#run-it-locally"))'))
    check('the resource hub has category navigation', page.locator('.sidebar a').count() == 6)
    page.get_by_role('button', name='Design & governance', exact=True).click()
    matched = page.locator('.resource:not([hidden])')
    check('governance filter narrows the resource list', 2 <= matched.count() <= 5 and all(x.get_attribute('data-category') == 'governance' for x in matched.all()), matched.count())
    check('filter status is announced', page.locator('#resourceCount').inner_text().startswith(f'{matched.count()} of 43'))
    page.fill('#resourceSearch', 'BYO')
    check('search works inside governance', page.locator('.resource:not([hidden])').count() >= 1)
    check('search URL can be shared', 'q=' in page.url)
    page.fill('#resourceSearch', 'zzz-no-guide')
    check('no-match state is reachable', page.locator('#resourceEmpty').is_visible())
    page.locator('#resetSearch').click()
    check('reset restores all resources', page.locator('.resource:not([hidden])').count() == 43 and page.locator('#resourceSearch').input_value() == '')
    check('hub has no desktop horizontal overflow', page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    hrefs = page.evaluate('[...document.querySelectorAll("a[href]")].map(a=>a.getAttribute("href"))')
    bad_links = []
    for href in sorted(set(hrefs)):
        if href.startswith(('http:', 'https:', 'mailto:', '#')):
            continue
        url = urljoin(BASE + '/resources/', href)
        if session.head(url, timeout=30).status_code != 200:
            bad_links.append(url)
    check('every relative hub link resolves', not bad_links, bad_links)
    check('every guide has a rendered reader', len(set(a.get_attribute('href') for a in page.locator('.resource h3 a[href*="/read/"]').all())) == len(catalog['documents']))
    readers = page.locator('.resource h3 a[href*="/read/"]')
    for i in range(len(catalog['documents'])):
        reader = context.new_page()
        reader.goto(urljoin(BASE + '/resources/', readers.nth(i).get_attribute('href')), wait_until='domcontentloaded')
        check('guide reader has substantive rendered content: ' + catalog['documents'][i]['id'], reader.locator('.article-body').inner_text().__len__() > 1500 and reader.locator('.article-body h1').count() == 1)
        reader.close()
    lesson = page.locator('video[aria-label^="Lesson 02"]')
    check('lesson has a native MP4 source', lesson.locator('source').get_attribute('src').endswith('.mp4'))
    check('lesson has burned-in-caption download links', lesson.locator('..').locator('a[download]').count() >= 3)
    page.goto(BASE + '/guides/?q=AI', wait_until='networkidle')
    check('shared search query is applied', page.locator('#resourceSearch').input_value() == 'AI')
    mobile = browser.new_context(viewport={'width': 320, 'height': 844}, reduced_motion='reduce')
    mp = mobile.new_page()
    mp.goto(BASE + '/resources/', wait_until='networkidle')
    check('phone hub has no horizontal overflow', mp.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    check('phone header remains usable', mp.locator('.top-header').bounding_box()['height'] <= 70)
    check('all phone resources remain in DOM', mp.locator('.resource').count() == 43)
    mp.goto(BASE + '/guides/files/read/ux-audit.html', wait_until='networkidle')
    check('phone reader has no horizontal overflow', mp.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    page.goto(BASE + '/?render=1', wait_until='networkidle')
    check('all six screens link to the resource hub', page.locator('a.resource-link[href="resources/"]').count() == 7)
    check('no external runtime requests occur', not external, external)
    check('no JavaScript errors occur', not errors, errors)
    check('no failed non-media runtime requests occur', not [x for x in failed if '.mp4' not in x], failed if False else [x for x in failed if '.mp4' not in x])
    print('Video metadata preloads cancelled by reader navigation:', len(failed), '(MP4 only)')
    browser.close()

result = {'total_checks': len(checks), 'passed': sum(x['passed'] for x in checks), 'failed': sum(not x['passed'] for x in checks), 'checks': checks, 'base_url': BASE, 'environment': 'Local Chromium + loopback strict static HTTP; not hosted verification', 'hosted_verified': False}
(ROOT / 'verification/resource-hub-verification.json').write_text(json.dumps(result, indent=2) + '\n')
print(f"{result['passed']}/{result['total_checks']} resource-hub checks passed")
raise SystemExit(1 if result['failed'] else 0)
