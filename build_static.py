#!/usr/bin/env python3
"""Export only browser assets and app documentation for static publication."""
from pathlib import Path
import shutil
from build_resources import main as build_resources_main
from zipfile import ZIP_DEFLATED, ZipFile
from public_metadata import metadata_tags, inject_metadata

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
FILES = [
    'index.html', 'pilot.html', 'audit.js', 'styles-audit.css', 'README.md', 'RESPONSIVE.md', 'LICENSE',
    'publishing-metadata.json', 'social-preview.png',
    'styles.css', 'styles-cost.css', 'styles-ux.css', 'styles-flow.css',
    'styles-document.css', 'styles-production.css', 'styles-responsive.css',
    'styles-matter-cards.css', 'styles-expansion.css', 'styles-practice.css', 'practice.js', 'matter-cards.js', 'modal-guardrails.js',
    'public-case-data.js', 'extension.js',
    'responsive.js', 'navigation.js', 'demo.js', 'document.js', 'production.js',
    'benchmark-data.js', 'benchmark-data.json', 'benchmark-data.csv',
    'benchmark-summary.json', 'build_benchmark.py',
    'assets/images/icon.png', 'public/manus-routes.json',
]


def main():
    if OUT.exists():
        if OUT.is_symlink():
            raise SystemExit('Refusing to replace a symlink export directory')
        shutil.rmtree(OUT)
    OUT.mkdir()
    entries = list(FILES)
    entries += [f'fonts/{p.name}' for p in sorted((ROOT / 'fonts').glob('*.*'))]
    for name in entries:
        src = ROOT / name
        if not src.is_file() or src.is_symlink():
            raise SystemExit(f'Missing regular export file: {name}')
        dest = OUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    public = __import__('json').loads((OUT / 'publishing-metadata.json').read_text())
    for name in ('index.html', 'pilot.html'):
        source = OUT / name
        metadata_path = '' if name == 'index.html' else name
        tags = metadata_tags(public['product']['title'], public['product']['short_description'], metadata_path)
        source.write_text(inject_metadata(source.read_text(), tags, name))
    shutil.copy2(OUT / 'public/manus-routes.json', OUT / 'manus-routes.json')
    legacy = OUT / 'guides/index.html'
    legacy.parent.mkdir(parents=True, exist_ok=True)
    legacy.write_text(r'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Meridian Resources — moved</title><meta name="robots" content="noindex"><script>(()=>{const path=location.pathname.replace(/^.*\/guides\/?/, "");location.replace("../resources/" + path + location.search + location.hash)})()</script><body><h1>Meridian Resources has moved.</h1><p><a href="../resources/">Open the resource library</a>.</p></body></html>
''')
    build_resources_main()
    browser_files = sorted(p for p in OUT.rglob('*') if p.is_file() and not p.is_symlink())
    archive = ROOT / 'meridian-prototype.zip'
    with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as z:
        for path in browser_files:
            z.write(path, path.relative_to(OUT).as_posix())
    with ZipFile(archive) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit(f'Export CRC failure: {bad}')
    print(f'Static export: {OUT} ({len(browser_files)} files, including root manifest)')
    print(f'Portable archive: {archive} ({archive.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
