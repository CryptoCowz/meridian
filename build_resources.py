#!/usr/bin/env python3
"""Assemble the public Meridian resource hub from curated, committed source files."""
from __future__ import annotations
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote
sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
import markdown
from public_metadata import metadata_tags, inject_metadata, reader_metadata_path
from cache_bust import bust_file

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'resource-hub'
OUT = ROOT / 'dist' / 'resources'
ORIGIN = 'https://semajhtims.com/meridian'


def human_size(n):
    return f'{n / 1024 / 1024:.1f} MB' if n >= 1024 * 1024 else f'{max(1, round(n / 1024))} KB'


def escaped(value):
    return html.escape(str(value), quote=True)


def render_cards(catalog):
    sections = []
    historical_by_section = {}
    for section in catalog['sections']:
        cards = []
        document_cards = {'current': []}
        for item in catalog['downloads']:
            if section['id'] != 'packages':
                continue
            cards.append(f'''<article class="resource" data-category="marketing" data-search="{escaped(item['title'] + ' ' + item['description'] + ' download zip')}"><div class="resource-top"><span class="tag">{escaped(item['type'])}</span><span class="format">ZIP / download</span></div><h3><a href="{item['download']}" download>{escaped(item['title'])}</a></h3><p>{escaped(item['description'])}</p><div class="audience"><strong>Use this for:</strong> offline review, reproduction and preparing a firm-specific pilot. Integrity checks and source evidence are included.</div><div class="resource-actions"><a href="{item['download']}" download>Download ZIP ↓</a></div><div class="file-meta">{item['size']} · December 2026</div></article>''')
        for item in catalog['documents']:
            if item['section'] != section['id']:
                continue
            search = ' '.join(str(item.get(k, '')) for k in ('title', 'description', 'audience', 'tags'))
            pdf = f' · <a class="download-link" href="{item["pdf"]["path"]}" target="_blank" rel="noopener">PDF ↗</a>' if item.get('pdf') else ''
            card = f'''<article class="resource" data-category="{escaped(item['category'])}" data-search="{escaped(search)}">
<div class="resource-top"><span class="tag">{escaped(item['type'])}</span><span class="format">{escaped(item['format'])}</span></div>
<h3><a href="{item['reader']}">{escaped(item['title'])}</a></h3><p>{escaped(item['description'])}</p>
<div class="audience"><strong>For:</strong> {escaped(item['audience'])}</div>
<div class="resource-actions"><a href="{item['reader']}">Read guide →</a><a class="download-link" href="{item['download']}" download>.md ↓</a>{pdf}</div>
<div class="file-meta">{item['size']} · Reviewed {escaped(item.get('reviewed', item['date']))}{' · HISTORICAL SNAPSHOT' if item.get('historical') else ''}</div></article>'''
            if item.get('historical'):
                historical_by_section.setdefault(item['section'], []).append(card)
            else:
                document_cards['current'].append(card)
        cards.extend(document_cards['current'])
        for item in catalog['media']:
            if item['section'] != section['id'] or item.get('video'):
                continue
            cards.append(f'''<article class="resource" data-category="marketing" data-search="{escaped(item['title'] + ' ' + item['description'] + ' visual asset')}"><div class="resource-top"><span class="tag">visual asset</span><span class="format">{escaped(item['type'])}</span></div><h3><a href="{item['download']}">{escaped(item['title'])}</a></h3><p>{escaped(item['description'])}</p><div class="resource-actions"><a href="{item['download']}">Open asset →</a></div><div class="file-meta">{item['size']}</div></article>''')
        sections.append(f'''<section class="resource-section" id="{section['id']}"><div class="section-head"><div><div class="eyebrow">{section['kicker']}</div><h2>{section['title']}</h2><p>{section['description']}</p></div></div><div class="cards">{''.join(cards)}</div>''')
        historical = historical_by_section.get(section['id'], [])
        if historical:
            sections[-1] += f'''<details class="resource-archive" id="historicalArchive-{section['id']}"><summary><span>Historical archive</span><span class="audit-small">{len(historical)} dated snapshot{'s' if len(historical) > 1 else ''} · older four-screen build and setup</span></summary><p>Original dated evidence is retained. Use the current guides above for operation; these records are not current instructions or new product claims.</p><div class="cards">{''.join(historical)}</div></details>'''
        if section['id'] == 'videos':
            videos = []
            for item in catalog['media']:
                if item['section'] != section['id'] or not item.get('video'):
                    continue
                links = f'<a href="{item["download"]}" download>Download MP4 ↓</a>'
                for caption in item['captions']:
                    links += f' · <a href="{caption["path"]}" download>{escaped(caption["type"])} captions ↓</a>'
                videos.append(f'''<article class="video-card{' landscape' if item.get('landscape') else ''}" data-category="marketing" data-search="{escaped(item['title'] + ' ' + item['description'] + ' instructional marketing')}"><div class="tag">{escaped(item['kind'])}</div><h3>{escaped(item['title'])}</h3><p>{escaped(item['description'])}</p><video controls preload="metadata" playsinline aria-label="{escaped(item['title'])}"><source src="{item['download']}" type="video/mp4">Your browser cannot play this video. <a href="{item['download']}">Download the MP4</a>.</video><div class="video-links">{links}</div><div class="file-meta">{item['size']} · {escaped(item['duration'])}</div></article>''')
            sections[-1] += '<h3 class="video-subhead" style="margin:32px 0 18px">Training walkthroughs / follow along with the local prototype</h3><div class="video-grid">' + ''.join(x for x in videos if 'Walkthrough' in x) + '</div><h3 style="margin:32px 0 18px">Legal-community story / full episodes + social cuts</h3><div class="video-grid">' + ''.join(x for x in videos if 'Walkthrough' not in x) + '</div>'
        sections[-1] += '</section>'
    return '\n'.join(sections)


def reader_page(item, files, docs):
    raw = (SOURCE / 'docs' / item['source']).read_text()
    source = html.escape(unquote(item['source']))
    def link(m):
        label, target = m.group(1), unquote(m.group(2))
        if target.startswith(('https://', 'http://', 'mailto:')):
            return m.group(0)
        name = Path(target.split('#', 1)[0]).name
        if name in docs:
            return f'<a href="{docs[name]["reader"]}">{label}</a>'
        return f'<span class="plain-reference">{label}</span>'
    raw = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, raw)
    body = markdown.markdown(raw, extensions=['markdown.extensions.tables', 'markdown.extensions.fenced_code', 'markdown.extensions.toc', 'markdown.extensions.sane_lists'])
    body = body.replace('<table>', '<div class="table-scroll" tabindex="0"><table>').replace('</table>', '</table></div>')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escaped(item['title'])} | Meridian Resources</title><meta name="description" content="{escaped(item['description'])}">
<link rel="stylesheet" href="../../styles.css"></head>
<body class="reader-page"><div class="trust-strip" role="note"><div><span class="trust-symbol" aria-hidden="true">◇</span><strong>SIMULATION · SYNTHETIC DATA · READ-ONLY CONCEPT</strong></div><a href="../../files/read/deployment.html">Readiness &amp; limits ↗</a></div><header class="mini-header"><a class="wordmark" href="../../">M<span>MERIDIAN</span></a><nav aria-label="Reader navigation"><a href="../../">Resource hub</a><a href="../../../">Open prototype</a></nav></header>
<main class="reader-layout"><aside class="reader-aside"><a href="../../">&larr; All resources</a><div class="eyebrow">{escaped(item['category'])}</div><h1>{escaped(item['title'])}</h1><p>{escaped(item['audience'])}</p><div class="guide-status">{'Historical record · original dated material retained below' if item.get('historical') else 'Current implementation guide'} · reviewed {escaped(item.get('reviewed', item['date']))}</div><a class="button" href="../../files/{escaped(item['source'])}" download>Download Markdown .md</a><div class="small-note">Source file {source} · reviewed {item.get('reviewed', item['date'])}. The published release adds professional mission-readiness practice and a dedicated video-and-marketing campaign; the six-screen product remains synthetic. Links to source scripts and private files are shown as plain text. Supporting reproduction packages are listed in the resource hub.</div></aside>
<article class="article-body">{body}<footer class="article-footer"><p>Readiness evidence and proposed production requirements are documented in the deployment guide; see Readiness &amp; limits above.</p><a href="../../">Return to the resource hub &rarr;</a></footer></article></main>
<footer class="site-footer"><span>MERIDIAN / RESOURCE ARCHIVE</span><span>Built for legal operations, product evaluation and governed pilot planning.</span></footer>
<script src="../../app.js" defer></script></body></html>'''


def main():
    if OUT.exists():
        if OUT.is_symlink():
            raise SystemExit('Refusing symlink resource destination')
        shutil.rmtree(OUT)
    (OUT / 'files').mkdir(parents=True)
    shutil.copy2(SOURCE / 'styles.css', OUT / 'styles.css')
    shutil.copy2(SOURCE / 'app.js', OUT / 'app.js')
    catalog = json.loads((SOURCE / 'catalog.json').read_text())
    catalog['documents'] = list({x['source']: x for x in catalog['documents']}.values())
    catalog['sections'] = list({x['id']: x for x in catalog['sections']}.values())
    docs = {x['source']: x for x in catalog['documents']}
    for item in catalog['documents']:
        src = SOURCE / 'docs' / item['source']
        if not src.is_file():
            raise SystemExit(f'Missing guide source: {item["source"]}')
        item['reader'] = f'files/read/{src.stem}.html'
        item['download'] = f'files/{src.name}'
        item['bytes'] = src.stat().st_size
        item['size'] = human_size(item['bytes'])
        item['format'] = 'Markdown / web reader'
        shutil.copy2(src, OUT / 'files' / src.name)
        if item.get('pdf'):
            item['pdf']['path'] = re.sub(r'^/(?:guides|resources)/', '', item['pdf']['path'])
            pdfsrc = SOURCE / item['pdf']['path']
            pdftarget = OUT / item['pdf']['path']
            pdftarget.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(pdfsrc, pdftarget)
        read = OUT / 'files' / 'read' / f'{src.stem}.html'
        read.parent.mkdir(parents=True, exist_ok=True)
        read.write_text(inject_metadata(reader_page(item, catalog['documents'], docs), metadata_tags(item['title'] + ' | Meridian Resources', item['description'], reader_metadata_path(item['reader'])), str(read)))
        bust_file(read)
    for item in catalog['media']:
        src = SOURCE / item['source']
        if not src.is_file():
            raise SystemExit(f'Missing media source: {item["source"]}')
        item['download'] = item['source']
        item['bytes'] = src.stat().st_size
        item['size'] = human_size(item['bytes'])
        target = OUT / 'media' / item['source'].removeprefix('media/')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
        for caption in item.get('captions', []):
            relative = re.sub(r'^/(?:guides|resources)/', '', caption['path'])
            caption['path'] = relative
            caption_target = OUT / relative
            caption_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(SOURCE / relative, caption_target)
    for item in catalog['downloads']:
        src = SOURCE / item['source']
        # The nested hub copy of the browser ZIP is an intentional 0-byte placeholder
        # so the public archive does not recurse. Point the hub at the complete
        # site-root package and keep the published size from the catalog.
        if item['source'] == 'downloads/meridian-browser-source-2026-12-30.zip':
            item['download'] = '../downloads/meridian-browser-source-2026-12-30.zip'
            item['bytes'] = int(item.get('bytes') or 121517982)
            if src.is_file() and src.stat().st_size > 0:
                item['bytes'] = src.stat().st_size
            item['size'] = human_size(item['bytes'])
            continue
        if not src.is_file():
            raise SystemExit(f'Missing download source: {item["source"]}')
        item['download'] = item['source']
        item['bytes'] = src.stat().st_size
        item['size'] = human_size(item['bytes'])
        target = OUT / 'downloads' / item['source'].removeprefix('downloads/')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    counts = f'{sum(x["type"] != "Still image" for x in catalog["documents"])} GUIDES · {sum(bool(x.get("video")) for x in catalog["media"])} VIDEOS · {sum(x["type"] == "Still image" for x in catalog["media"])} VISUALS · {len(catalog["downloads"])} DOWNLOADS'
    page = (SOURCE / 'index.html').read_text().replace('__CATALOG__', json.dumps(catalog, ensure_ascii=False).replace('</', '<\\/')).replace('__SECTIONS__', render_cards(catalog)).replace('__COUNTS__', counts)
    (OUT / 'index.html').write_text(inject_metadata(page, metadata_tags('Meridian Resource Library', 'Explore 33 guides, instructional videos, legal-community stories and research for the synthetic Meridian matter-control prototype.', 'resources/'), 'resource hub'))
    bust_file(OUT / 'index.html')
    all_files = sorted(p for p in OUT.rglob('*') if p.is_file())
    manifest = {
        'resource_path': '/resources/',
        'legacy_resource_path': '/guides/',
        'documents': len(catalog['documents']),
        'media': len(catalog['media']),
        'downloads': len(catalog['downloads']),
        'browser_files': len(all_files),
        'catalog': catalog,
        'files': [{'path': p.relative_to(OUT).as_posix(), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in all_files],
    }
    (ROOT / 'resource-hub-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Resource hub: {len(catalog["documents"])} guides, {len(catalog["media"])} media files, {len(catalog["downloads"])} packages; {len(all_files)} published files')


if __name__ == '__main__':
    main()
