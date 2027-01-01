#!/usr/bin/env python3
"""Add content-hash query tags to static CSS, JS and image references.

Network Solutions can keep CSS, images and HTML cached after an upload.
A ?v=<short hash> tag makes browsers request the new file immediately.
This helper is static-host friendly and does not change server configuration.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent
ASSET_SUFFIXES = {'.css', '.js', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.ico'}
ATTR_RE = re.compile(
    r'''(?P<prefix>\b(?:href|src|data-lightbox)\s*=\s*)(?P<quote>["'])(?P<url>[^"']+)(?P=quote)''',
    re.I,
)
IMPORT_RE = re.compile(
    r'''(?P<prefix>@import\s+url\()(?P<quote>["']?)(?P<url>[^"')]+)(?P=quote)(?P<suffix>\))''',
    re.I,
)


def short_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def versioned_url(url: str, asset: Path) -> str:
    parts = urlsplit(url)
    query = '&'.join(
        item for item in parts.query.split('&')
        if item and not item.startswith('v=')
    )
    tag = 'v=' + short_hash(asset)
    query = f'{query}&{tag}' if query else tag
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))


def resolve_asset(html_path: Path, url: str) -> Path | None:
    parts = urlsplit(url)
    if parts.scheme or parts.netloc or url.startswith(('#', 'mailto:', 'data:')):
        return None
    relative = unquote(parts.path)
    if not relative or Path(relative).suffix.lower() not in ASSET_SUFFIXES:
        return None
    candidate = (html_path.parent / relative).resolve()
    if candidate.is_file():
        return candidate
    # Guide readers point at ../../../styles.css, which is the site-root stylesheet.
    # During a resources-only build that export file may not exist yet.
    stripped = Path(*[part for part in Path(relative).parts if part != '..'])
    fallback = (ROOT / stripped).resolve()
    if fallback.is_file():
        return fallback
    named = ROOT / Path(relative).name
    if named.is_file() and named.suffix.lower() in ASSET_SUFFIXES:
        return named
    return None


def bust_html(document: str, html_path: Path) -> str:
    def replace_attr(match: re.Match[str]) -> str:
        url = match.group('url')
        asset = resolve_asset(html_path, url)
        if asset is None:
            return match.group(0)
        return f"{match.group('prefix')}{match.group('quote')}{versioned_url(url, asset)}{match.group('quote')}"

    def replace_import(match: re.Match[str]) -> str:
        url = match.group('url')
        asset = resolve_asset(html_path, url)
        if asset is None:
            return match.group(0)
        quote = match.group('quote')
        return f"{match.group('prefix')}{quote}{versioned_url(url, asset)}{quote}{match.group('suffix')}"

    document = ATTR_RE.sub(replace_attr, document)
    return IMPORT_RE.sub(replace_import, document)


def bust_file(html_path: Path) -> bool:
    original = html_path.read_text()
    updated = bust_html(original, html_path)
    if updated != original:
        html_path.write_text(updated)
        return True
    return False


def bust_css(css_path: Path) -> bool:
    original = css_path.read_text()

    def replace_import(match: re.Match[str]) -> str:
        url = match.group('url')
        asset = resolve_asset(css_path, url)
        if asset is None:
            return match.group(0)
        quote = match.group('quote')
        return f"{match.group('prefix')}{quote}{versioned_url(url, asset)}{quote}{match.group('suffix')}"

    updated = IMPORT_RE.sub(replace_import, original)
    if updated != original:
        css_path.write_text(updated)
        return True
    return False


def bust_css_tree(root: Path) -> int:
    changed = 0
    # Imported files first so a parent stylesheet hash includes the child tag.
    paths = sorted(root.rglob('*.css'), key=lambda path: len(path.parts), reverse=True)
    for _ in range(4):
        round_changed = 0
        for path in paths:
            if bust_css(path):
                round_changed += 1
        changed += round_changed
        if not round_changed:
            break
    return changed


def bust_tree(root: Path) -> int:
    changed = 0
    for path in sorted(root.rglob('*.html')):
        if bust_file(path):
            changed += 1
    return changed


def social_image_url(origin: str) -> str:
    image = ROOT / 'social-preview.png'
    base = origin.rstrip('/') + '/social-preview.png'
    if image.is_file():
        return versioned_url(base, image)
    return base


def main() -> None:
    targets = [
        ROOT / 'index.html',
        ROOT / 'pilot.html',
        ROOT / 'resource-hub' / 'index.html',
        ROOT / 'resource-hub' / 'marketing' / 'index.html',
        ROOT / 'resource-hub' / 'marketing' / 'toolkit' / 'index.html',
    ]
    css_changed = bust_css_tree(ROOT)
    changed = [str(path.relative_to(ROOT)) for path in targets if path.is_file() and bust_file(path)]
    dist = ROOT / 'dist'
    if dist.is_dir():
        css_changed += bust_css_tree(dist)
        changed.extend(
            str(path.relative_to(ROOT))
            for path in sorted(dist.rglob('*.html'))
            if bust_file(path)
        )
    print(f'Cache-bust tags updated in {len(changed)} HTML files and {css_changed} CSS imports')
    for name in changed:
        print(name)


if __name__ == '__main__':
    main()
