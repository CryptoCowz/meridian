#!/usr/bin/env python3
"""Export reviewed browser assets, guide library and public marketing campaign."""
from pathlib import Path
import hashlib
import json
import shutil
from build_resources import main as build_resources_main
from build_marketing_page import main as build_marketing_main, VIDEOS, DELIVERY
from zipfile import ZIP_DEFLATED, ZipFile
from public_metadata import metadata_tags, inject_metadata
from cache_bust import bust_css_tree, bust_file, bust_tree

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
FILES = [
    'index.html', 'pilot.html', 'audit.js', 'styles-audit.css', 'README.md', 'RESPONSIVE.md', 'LICENSE',
    'publishing-metadata.json', 'social-preview.png',
    'styles.css', 'styles-cost.css', 'styles-ux.css', 'styles-flow.css',
    'styles-document.css', 'styles-production.css', 'styles-responsive.css',
    'styles-matter-cards.css', 'styles-expansion.css', 'styles-practice.css', 'practice.js', 'matter-cards.js', 'modal-guardrails.js',
    'public-case-data.js', 'extension.js', 'responsive.js', 'navigation.js', 'demo.js', 'document.js', 'production.js',
    'benchmark-data.js', 'benchmark-data.json', 'benchmark-data.csv', 'benchmark-summary.json', 'build_benchmark.py',
    'assets/images/icon.png', 'public/manus-routes.json',
]


def build_public_marketing():
    source = ROOT / 'resource-hub/marketing'
    shutil.copytree(source, OUT / 'marketing')
    page = OUT / 'marketing/index.html'
    page.write_text(inject_metadata(page.read_text(), metadata_tags('Meridian — Professional progress. Governed judgment.', 'Published mission-readiness campaign: source discipline, correct uncertainty, human-governed practice, six mechanics, original infographics and three episodes with social cuts and captions. Synthetic prototype; no legal advice.', 'marketing/'), str(page)))
    bust_tree(OUT / 'marketing')
    media = OUT / 'media/marketing/mission-readiness'
    shutil.copytree(VIDEOS / 'final', media / 'videos')
    shutil.copytree(ROOT / 'resource-hub/media/marketing/mission-readiness/infographics', media / 'infographics')
    shutil.copytree(DELIVERY / 'marketing/assets/captions', media / 'captions')
    (OUT / 'downloads').mkdir(parents=True, exist_ok=True)
    shutil.copy2(DELIVERY / 'Meridian-Gamification-Marketing-Package.zip', OUT / 'downloads/meridian-gamification-marketing-package.zip')


def main():
    if OUT.exists():
        if OUT.is_symlink():
            raise SystemExit('Refusing to replace a symlink export directory')
        shutil.rmtree(OUT)
    OUT.mkdir()
    # Assemble source media before the hub computes its copied-file manifest.
    build_marketing_main()
    entries = list(FILES)
    entries += [f'fonts/{p.name}' for p in sorted((ROOT / 'fonts').glob('*.*'))]
    for name in entries:
        src = ROOT / name
        if not src.is_file() or src.is_symlink():
            raise SystemExit(f'Missing regular export file: {name}')
        dest = OUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    bust_css_tree(OUT)
    public = json.loads((OUT / 'publishing-metadata.json').read_text())
    for name in ('index.html', 'pilot.html'):
        source = OUT / name
        metadata_path = '' if name == 'index.html' else name
        tags = metadata_tags(public['product']['title'], public['product']['short_description'], metadata_path)
        source.write_text(inject_metadata(source.read_text(), tags, name))
        bust_file(source)
    shutil.copy2(OUT / 'public/manus-routes.json', OUT / 'manus-routes.json')
    legacy = OUT / 'guides/index.html'
    legacy.parent.mkdir(parents=True, exist_ok=True)
    legacy.write_text(r'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Meridian Resources — moved</title><meta name="robots" content="noindex"><script>(()=>{const path=location.pathname.replace(/^.*\/guides\/?/, "");location.replace("../resources/" + path + location.search + location.hash)})()</script><body><h1>Meridian Resources has moved.</h1><p><a href="../resources/">Open the resource library</a>.</p></body></html>
''')
    (ROOT / 'resource-hub/downloads/meridian-browser-source-2026-12-30.zip').parent.mkdir(parents=True, exist_ok=True)
    (ROOT / 'resource-hub/downloads/meridian-browser-source-2026-12-30.zip').write_bytes(b'')
    shutil.copy2(DELIVERY / 'Meridian-Gamification-Marketing-Package.zip', ROOT / 'resource-hub/downloads/meridian-gamification-marketing-package.zip')
    build_resources_main()
    build_public_marketing()
    browser_files = sorted(p for p in OUT.rglob('*') if p.is_file() and not p.is_symlink())
    archive = ROOT / 'meridian-prototype.zip'
    with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as z:
        for path in browser_files:
            z.write(path, path.relative_to(OUT).as_posix())
    with ZipFile(archive) as z:
        if z.testzip():
            raise SystemExit('Export CRC failure')
    target = OUT / 'downloads/meridian-browser-source-2026-12-30.zip'
    shutil.copy2(archive, target)
    # The public ZIP intentionally excludes itself. Update its manifest after copying.
    manifest_path = ROOT / 'resource-hub-manifest.json'
    manifest = json.loads(manifest_path.read_text())
    relative = target.relative_to(OUT).as_posix()
    entry = {'path': relative, 'bytes': target.stat().st_size, 'sha256': hashlib.sha256(target.read_bytes()).hexdigest()}
    manifest['files'] = [item for item in manifest['files'] if item['path'] != relative]
    manifest['files'].append(entry)
    manifest['files'].sort(key=lambda x: x['path'])
    manifest['browser_files'] = len(manifest['files'])
    for item in manifest['catalog']['downloads']:
        if item['source'] == 'downloads/' + target.name:
            item.update(bytes=entry['bytes'], size=f'{entry["bytes"]/1024/1024:.1f} MB')
    manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
    catalog_path = ROOT / 'resource-hub/catalog.json'
    catalog = json.loads(catalog_path.read_text())
    for item in catalog['downloads']:
        if item['source'] == 'downloads/' + target.name:
            item['bytes'] = entry['bytes']
    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + '\n')
    print(f'Static export: {OUT} ({len(manifest["files"])} published files including current browser ZIP)')
    print(f'Portable archive: {archive} ({archive.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
