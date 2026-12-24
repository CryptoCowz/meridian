#!/usr/bin/env python3
"""Build a clean, browser-only web archive from the saved HEAD checkpoint.

The archive contains no Git metadata, local state, credentials or source-only
test tools. This does not publish the site or change the stored route policy.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import tarfile
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
BUILD_COMMAND = 'python3 build_static.py'
OUTPUT_DIRECTORY = 'dist'
CANONICAL_ORIGIN = 'https://meridian-zez4kldj.manus.space/'
ZIP_NAME = 'meridian-web-deployment.zip'


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def archive_digest(files: list[tuple[str, bytes]]) -> str:
    return sha256('\n'.join(sha256(data) for _, data in files).encode())


def extract_checkpoint(destination: Path) -> str:
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    archive = subprocess.check_output(['git', 'archive', 'HEAD'], cwd=ROOT)
    destination.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:') as bundle:
        for member in bundle.getmembers():
            rel = PurePosixPath(member.name)
            if rel.is_absolute() or '..' in rel.parts:
                raise SystemExit('Unsafe checkpoint archive member')
            target = destination.joinpath(*rel.parts)
            if target.is_symlink():
                raise SystemExit('Checkpoint archive contains a symlink')
            if member.isfile():
                with bundle.extractfile(member) as source, target.open('wb') as output:
                    output.write(source.read())
            elif member.isdir():
                target.mkdir(parents=True, exist_ok=True)
    return commit


def load_export(checkout: Path) -> list[tuple[str, bytes]]:
    export = checkout / OUTPUT_DIRECTORY
    files = sorted(p for p in export.rglob('*') if p.is_file())
    if len(files) < 130 or not (export / 'guides' / 'index.html').is_file():
        raise SystemExit(f'Incomplete browser export: {len(files)} files')
    if not (export / 'index.html').is_file():
        raise SystemExit('Export is missing its root index.html')
    if (export / 'manus-routes.json').read_bytes() != (export / 'public/manus-routes.json').read_bytes():
        raise SystemExit('Root and source route manifests differ')
    routes = json.loads((export / 'manus-routes.json').read_text())
    if [r['path'] for r in routes.get('routes', [])] != ['/', '/guides/']:
        raise SystemExit('Export manifest is missing the resource hub route')
    result = []
    for path in files:
        if path.is_symlink():
            raise SystemExit('Export contains a symlink')
        rel = path.relative_to(export).as_posix()
        data = path.read_bytes()
        local_export = ROOT / OUTPUT_DIRECTORY / path.relative_to(export)
        if not local_export.is_file() or local_export.read_bytes() != data:
            raise SystemExit(f'Clean export differs from the reviewed workspace: {rel}')
        result.append((rel, data))
    return result


def write_zip(files: list[tuple[str, bytes]], output: Path) -> None:
    with ZipFile(output, 'w', ZIP_DEFLATED, compresslevel=9) as bundle:
        for name, data in files:
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data)
    with ZipFile(output) as bundle:
        if bundle.testzip() is not None:
            raise SystemExit('ZIP CRC check failed')
        if sorted(bundle.namelist()) != sorted(name for name, _ in files):
            raise SystemExit('ZIP file inventory differs from the clean export')
        for name, data in files:
            if bundle.read(name) != data:
                raise SystemExit(f'ZIP content differs after extraction: {name}')


def write_guide(output: Path, *, commit: str, files: list[tuple[str, bytes]],
                zip_hash: str, zip_bytes: int, generated_at: str) -> None:
    digest = archive_digest(files)
    guide = f'''# Meridian web deployment

The deployment archive contains the complete browser application in {len(files)} files. Its ZIP SHA-256 is:

```text
{zip_hash}
```

Archive size: {zip_bytes:,} bytes. Checkpoint: `{commit}`. Packaged: {generated_at} UTC. The file-byte identity digest is `{digest}`. That identity digest covers the ordered file hashes, so it differs from the ZIP hash.

## Deploy the files at the website root

Extract the ZIP directly into an empty public website directory. `index.html`, the JavaScript, CSS, images, bundled fonts and `manus-routes.json` must remain at their archived relative paths. No Python, Node.js, package installation or build step is needed on the host.

```bash
unzip meridian-web-deployment.zip -d site
cd site
```

Serve the directory over HTTPS. Do not open `index.html` as a `file://` URL for a deployment test. Keep assets relative to the website root; no external font or legal-service connection is required by the application.

## Configure strict static routing

Return HTTP 404 for missing pages and assets. Disable SPA/history fallback, and do not serve `index.html` for every unknown path. The saved Manus project policy is `/*` to `static`, without `spaFallback`. Unknown paths must not return the application document.

Enable only the GET and HEAD request methods required to serve a static site. `/health` is a development preview endpoint, not part of this export; on the strict published site it is a missing route. Manus static 404 responses use an empty platform error body. A different static host may supply its own 404 page while preserving the 404 status.

## Match the stored Manus configuration

These are the stored project values read from the bound project at packaging time, configuration revision 4:

```json
{json.dumps({'build': {'command': BUILD_COMMAND, 'outputDirectory': OUTPUT_DIRECTORY}, 'routes': [{'path': '/*', 'target': 'static'}], 'features': {'server': False, 'database': False}, 'publishing': {'auto_publish': False}}, indent=2)}
```

For the existing Manus project, that build already exports these browser files. The ZIP is a deployment artifact, not a new publishing command or a receipt that a public release has occurred. Automatic publishing remains disabled; publication requires an owner action or a new explicit request. This package did not change the existing public site.

## Confirm the deployed responses

1. `/` and `/index.html` must return 200 with the application HTML. Open the root URL and exercise Command → Matter Control → Flight Deck → Client Room → Evidence Library → AI Controls.
2. `/guides/` must return 200 with the resource hub. It contains 31 explained guides and readers, nine videos, six visual assets and three downloadable packages. Confirm guide readers, MP4 sources and VTT captions return their correct MIME types. Video delivery should support byte ranges on the production host.
3. `/manus-routes.json` must return 200 JSON, not HTML. `/social-preview.png` must return the 1200 × 630 PNG. Confirm a representative CSS file and bundled font also return 200 with their expected MIME types.
4. `/missing-page` and `/missing.json` must return 404 without the application HTML. Check a generated sitemap/robots document against the new host rather than assuming its contents.
5. The existing canonical and `og:url` tags target `{CANONICAL_ORIGIN}`. Keep them consistent with the permanent production origin. If the site moves to a different domain, update those tags in `index.html`, the guide hub and the metadata record before public use.
6. After a deployment containing the preview image, verify its absolute public URL and matching Open Graph/Twitter image tags. The packaged image exists, but those absolute image tags are intentionally unset until public availability is verified.

## What the application does and stores

Meridian is a synthetic, document-first legal-operations prototype with six screens, four local readiness controls and a launch-style interface. All client matters, clauses, synthetic source excerpts, permissions, signatures, messages and cost cohorts are fictional or synthetic. Four attributed public court opinions and three public guidance documents are research evidence, not client records or legal advice. There are no live iManage, Outlook, Teams, Billing, SPM or Client Room connections, real model calls or production permission service. The AI Controls workspace and local draft reviewer simulate firm policy; they do not authenticate, configure or call a provider.

The application uses local browser storage keys `meridian.matter.v1` and `meridian.production.v1`. A normal local draft review can write `meridian-demo-review` to this tab's session storage; that record is explicitly unsigned, undelivered and not durable evidence. Users control their local demo state. `?render=1` ignores saved state and suppresses writes. Do not enter real client documents or sensitive information into this concept demo.

The current source has 59 left-rail controls and 15 destinations across six screens. Local Chromium acceptance passed 390 navigation checks, 58 evidence/policy checks, 186 original browser checks, 261 matter-card checks, 93 responsive checks and 165 resource-hub checks. These are local checks, not newly executed checks of the public host. Mobile layout was checked in Chromium; Safari and screen-reader behavior remain untested. Hosted route matching, video byte-range delivery, generated sitemap/robots documents, caching, HTML enrichment and any new domain still need checks on the actual deployment. The current ZIP describes this December 24 six-screen/resource-hub build; an archived guide is a dated snapshot, not a new public-deployment receipt.

## Verify the archive

Keep this guide, the ZIP and its adjacent `.sha256` file together. From the download directory:

```bash
sha256sum -c meridian-web-deployment.sha256
unzip -t meridian-web-deployment.zip
```

To rebuild this archive from the same saved source on a machine with Python 3 and the project's Git history:

```bash
git checkout {commit}
python3 package_web_deployment.py --output-dir /tmp/meridian-web-delivery
```

The packaging script rebuilds from `git archive HEAD` with `{BUILD_COMMAND}`, verifies the reviewed export bytes and creates a deterministic ZIP. It does not modify the stored hosted configuration or publish the website.
'''
    output.write_text(guide)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=Path('/home/ubuntu/meridian-delivery'))
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if output == ROOT or ROOT in output.parents:
        raise SystemExit('Choose a delivery directory outside the source workspace')
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='meridian-web-package-') as scratch:
        checkout = Path(scratch) / 'checkpoint'
        commit = extract_checkpoint(checkout)
        subprocess.run(['sh', '-eu', '-c', BUILD_COMMAND], cwd=checkout, check=True)
        files = load_export(checkout)
        print(f'Verified clean checkpoint export: {len(files)} browser files from {commit}')
        zip_path = output / ZIP_NAME
        write_zip(files, zip_path)
        zip_bytes = zip_path.read_bytes()
        zip_hash = sha256(zip_bytes)
        checksum_path = output / 'meridian-web-deployment.sha256'
        checksum_path.write_text(f'{zip_hash}  {ZIP_NAME}\n')
        generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        guide_path = output / 'DEPLOYMENT.md'
        write_guide(guide_path, commit=commit, files=files, zip_hash=zip_hash,
                    zip_bytes=len(zip_bytes), generated_at=generated_at)
        manifest = {
            'source_commit': commit,
            'generated_at': generated_at,
            'build_command': BUILD_COMMAND,
            'output_directory': OUTPUT_DIRECTORY,
            'browser_file_count': len(files),
            'file_byte_identity_sha256': archive_digest(files),
            'archive_filename': ZIP_NAME,
            'archive_bytes': len(zip_bytes),
            'archive_sha256': zip_hash,
            'checksum_filename': checksum_path.name,
            'deployment_guide': guide_path.name,
            'publication_performed': False,
            'publication_authorized': False,
            'stored_routes': [{'path': '/*', 'target': 'static'}],
            'stored_features': {'server': False, 'database': False},
            'stored_auto_publish': False,
            'canonical_origin': CANONICAL_ORIGIN,
            'local_browser_checks': {'navigation_passed': 390, 'expansion_passed': 58, 'original_passed': 186, 'matter_cards_passed': 261, 'responsive_passed': 93, 'resource_hub_passed': 165, 'failed': 0},
            'evidence': ['verification/navigation-baseline.json', 'verification/expansion-verification.json', 'verification/matter-cards-verification.json', 'verification/resource-hub-verification.json', 'research/2026-12-24/07-ux-audit-actions.md'],
            'hosted_deployment_verified': False,
        }
        manifest_path = output / 'package-manifest.json'
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n')
        print(f'ZIP: {zip_path} ({len(zip_bytes):,} bytes)')
        print(f'ZIP SHA-256: {zip_hash}')
        print(f'Guide: {guide_path}')
        print(f'Manifest: {manifest_path}')
        print('CRC, extraction bytes and checksum verified. No publication was performed.')


if __name__ == '__main__':
    main()
