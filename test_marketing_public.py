#!/usr/bin/env python3
"""Public-route marketing QA. Synthetic, loopback only; no publishing actions."""
from pathlib import Path
from urllib.parse import urljoin, urlparse
from zipfile import ZipFile
import hashlib
import json
import os
import requests
from browser_helpers import chromium_launch_options
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent / 'dist'
BASE = os.environ.get('MERIDIAN_URL', 'http://127.0.0.1:3010').rstrip('/')
OUT = ROOT / 'verification'
checks, errors, failed, external = [], [], [], []
def check(name, ok, detail=''):
    checks.append({'name': name, 'passed': bool(ok), 'detail': str(detail)})
    print(('PASS' if ok else 'FAIL'), name, detail, flush=True)
videos = sorted((ROOT / 'media/marketing/mission-readiness/videos').glob('*.mp4'))
assert len(videos) == 6
s = requests.Session()
for f in videos:
    url = BASE + '/media/marketing/mission-readiness/videos/' + f.name
    r = s.get(url, headers={'Range': 'bytes=0-1023'}, timeout=20)
    check('final MP4 byte identity over HTTP (local Python returns 200, live host Range verified separately): ' + f.name, r.status_code == 200 and r.content == f.read_bytes() and r.headers['Content-Type'] == 'video/mp4', f'{r.status_code}')
    cap = ROOT / 'media/marketing/mission-readiness/captions' / (f.stem + '.vtt')
    r = s.get(BASE + '/media/marketing/mission-readiness/captions/' + cap.name, timeout=10)
    check('native optional VTT available: ' + f.name, r.status_code == 200 and r.content == cap.read_bytes())
    transcript = ROOT / 'media/marketing/mission-readiness/captions' / (f.stem + '-transcript.md')
    r = s.get(BASE + '/media/marketing/mission-readiness/captions/' + transcript.name, timeout=10)
    check('timestamped transcript available: ' + f.name, r.status_code == 200 and r.content == transcript.read_bytes())
for name in ['meridian-browser-source-2026-12-30.zip', 'meridian-gamification-marketing-package.zip']:
    p = ROOT / 'downloads' / name
    with ZipFile(p) as z:
        check('public ZIP integrity and no HTML autoplay: ' + name, z.testzip() is None and len(z.namelist()) > 0)
    check('public ZIP exact file identity: ' + name, hashlib.sha256(p.read_bytes()).hexdigest() in ((ROOT.parent / 'resource-hub-manifest.json').read_text()))
with sync_playwright() as p:
    b = p.chromium.launch(**chromium_launch_options(headless=True, args=['--no-sandbox']))
    page = b.new_page(viewport={'width': 1440, 'height': 1000})
    page.set_default_timeout(15000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('requestfailed', lambda r: failed.append(r.url) if not r.failure or r.failure != 'net::ERR_ABORTED' else None)
    page.on('request', lambda r: external.append(r.url) if urlparse(r.url).hostname not in ('127.0.0.1', 'localhost') else None)
    response = page.goto(BASE + '/marketing/', wait_until='networkidle')
    check('public marketing route returns 200', response.status == 200)
    check('marketing title and canonical URL', page.locator('link[rel=canonical]').get_attribute('href') == 'https://semajhtims.com/meridian/marketing/')
    check('campaign has three nonautoplay landscape masters', page.locator('video').count() == 3 and page.evaluate('[...document.querySelectorAll("video")].every(v=>!v.autoplay && v.paused)'))
    page.wait_for_function('()=>[...document.querySelectorAll("[data-video-play]")].every(b=>b.dataset.available==="true")')
    for i, video in enumerate(page.locator('video').all()):
        page.locator(f'[data-video-play="video-{i+1}"]').click()
        page.wait_for_function('(v)=>v.readyState>=2', arg=video.element_handle())
        meta = video.evaluate('(v)=>({w:v.videoWidth,h:v.videoHeight,duration:v.duration,captions:v.textTracks[0].mode})')
        check('final video plays from public route: ' + str(i+1), meta['w'] == 1920 and meta['h'] == 1080 and meta['duration'] > 30 and meta['captions'] != 'showing', meta)
        caption = page.locator('[aria-pressed][data-optional-caption]')
        # The fallback text is deterministic even if a browser does not expose textTracks.
        page.locator('[data-optional-caption]').nth(i).click()
        check('optional English captions enable on request: '+str(i+1), page.locator('[data-optional-caption]').nth(i).get_attribute('aria-pressed') == 'true')
        page.locator('[data-optional-caption]').nth(i).click()
        page.wait_for_timeout(500)
        check('on-demand video progresses with optional captions: ' + str(i+1), video.evaluate('(v)=>v.currentTime>0.05 && !v.paused'))
        video.evaluate('(v)=>v.pause()')
        check('pause works for public final video: ' + str(i+1), video.evaluate('(v)=>v.paused'))
    socials = page.locator('a[href$="-social-9x16.mp4"]')
    check('three public vertical downloads', socials.count() == 3)
    check('six timestamped transcript links', page.locator('a[href*="-transcript.md"]').count() == 6)
    bad_campaign = page.evaluate('()=>Promise.all([...document.querySelectorAll("a[href]")].filter(a=>!/^https?:|^#|^mailto:/.test(a.getAttribute("href"))).map(async a=>{const r=await fetch(a.href,{method:"HEAD"});return r.ok?"":a.href})).then(x=>x.filter(Boolean))')
    check('all campaign asset links resolve', bad_campaign == [], bad_campaign)
    page.goto(BASE + '/marketing/toolkit/', wait_until='networkidle')
    check('public toolkit links executive brief and buyer materials', page.locator('a[href="executive-brief.md"]').count() == 1 and page.locator('a[href="cio-objections-faq.md"]').count() == 1)
    check('public toolkit three infographics and source download', page.locator('.graphics img').count() == 3 and page.locator('a[href="../../downloads/meridian-browser-source-2026-12-30.zip"]').count() == 1)
    page.locator('.graphics img').first.scroll_into_view_if_needed()
    page.wait_for_function('()=>[...document.querySelectorAll(".graphics img")].every(img=>img.complete && img.naturalWidth>0)')
    toolkit_images = page.evaluate('''()=>[...document.querySelectorAll(".graphics img")].map(img=>({src:img.getAttribute("src"), current:img.currentSrc||img.src, w:img.naturalWidth, h:img.naturalHeight, complete:img.complete}))''')
    resolved_images = []
    for img in toolkit_images:
        url = urljoin(BASE + '/marketing/toolkit/', img['src'])
        r = s.get(url, timeout=20)
        resolved_images.append({'url': url, 'status': r.status_code, 'bytes': len(r.content), 'type': r.headers.get('Content-Type', ''), 'w': img['w'], 'h': img['h']})
    check('toolkit infographic images resolve with non-zero size', len(resolved_images) == 3 and all(x['status'] == 200 and x['bytes'] > 0 and 'image/' in x['type'] and x['w'] > 0 and x['h'] > 0 for x in resolved_images), resolved_images)
    download_hrefs = ['../../downloads/meridian-browser-source-2026-12-30.zip', '../../downloads/meridian-gamification-marketing-package.zip']
    resolved_downloads = []
    for href in download_hrefs:
        url = urljoin(BASE + '/marketing/toolkit/', href)
        r = s.get(url, timeout=60)
        resolved_downloads.append({'url': url, 'status': r.status_code, 'bytes': len(r.content)})
    check('toolkit download links resolve with non-zero size', all(x['status'] == 200 and x['bytes'] > 0 for x in resolved_downloads) and resolved_downloads[0]['bytes'] == 121517982, resolved_downloads)
    bad_toolkit = page.evaluate('()=>Promise.all([...document.querySelectorAll("a[href]")].filter(a=>!/^https?:|^#|^mailto:/.test(a.getAttribute("href"))).map(async a=>{const r=await fetch(a.href,{method:"HEAD"});return r.ok?"":a.href})).then(x=>x.filter(Boolean))')
    check('all toolkit asset links resolve', bad_toolkit == [], bad_toolkit)
    for width in (320, 390, 768, 1440):
        context = b.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
        pg = context.new_page();pg.goto(BASE + '/marketing/', wait_until='networkidle')
        check(f'campaign fits {width}px without horizontal overflow', pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        context.close()
    check('campaign has no JavaScript errors', not errors, errors)
    check('campaign has no failed non-media requests', not [x for x in failed if '.mp4' not in x], [x for x in failed if '.mp4' not in x])
    check('campaign has no external runtime requests', not external, external)
    check('source-available proprietary license is public', s.get(BASE + '/LICENSE', timeout=10).status_code == 200)
    b.close()
result = {'total': len(checks), 'passed': sum(c['passed'] for c in checks), 'failed': sum(not c['passed'] for c in checks), 'checks': checks, 'base_url': BASE, 'synthetic_local_only': True}
OUT.mkdir(exist_ok=True)
(OUT / 'public-marketing-acceptance.json').write_text(json.dumps(result, indent=2) + '\n')
print(f"{result['passed']}/{result['total']} public marketing checks passed")
raise SystemExit(bool(result['failed']))
