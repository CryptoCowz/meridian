# Meridian web deployment

The deployment archive contains the complete six-screen application and resource hub in 148 browser files. Its ZIP SHA-256 is:

```text
23da0d052474ab87d42754da7a3e30595daeaec525b7dc90f42476dc54528df8
```

Archive size: 1,567,780 bytes. Checkpoint: `a72039ab7e7f72c2dbd515c3b61a08fc92a9bd2f`. Packaged: 2026-12-24T18:55:55+00:00 UTC. The file-byte identity digest is `3b1eb97eba2cdf9332853035bcec4877bb71c692ca235c30709c10c0851cec7f`. That identity digest covers the ordered file hashes, so it differs from the ZIP hash.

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
{
  "build": {
    "command": "python3 build_static.py",
    "outputDirectory": "dist"
  },
  "routes": [
    {
      "path": "/*",
      "target": "static"
    }
  ],
  "features": {
    "server": false,
    "database": false
  },
  "publishing": {
    "auto_publish": false
  }
}
```

For the existing Manus project, that build already exports these browser files. The ZIP is a deployment artifact, not a new publishing command or a receipt that a public release has occurred. Automatic publishing remains disabled; publication requires an owner action or a new explicit request. This package did not change the existing public site.

## Confirm the deployed responses

1. `/` and `/index.html` must return 200 with the application HTML. Open the root URL and exercise Command → Matter Control → Flight Deck → Client Room → Evidence Library → AI Controls.
2. `/manus-routes.json` must return 200 JSON, not HTML. `/social-preview.png` must return the 1200 × 630 PNG. Confirm a representative CSS file and bundled font also return 200 with their expected MIME types.
3. `/missing-page` and `/missing.json` must return 404 without the application HTML. Check a generated sitemap/robots document against the new host rather than assuming its contents.
4. The existing canonical and `og:url` tags target `https://meridian-zez4kldj.manus.space/`. Keep them consistent with the permanent production origin. If the site moves to a different domain, update those tags in `index.html` and the metadata record before public use.
5. After a deployment containing the preview image, verify its absolute public URL and matching Open Graph/Twitter image tags. The packaged image exists, but those absolute image tags are intentionally unset until public availability is verified.

## What the application does and stores

Meridian is a synthetic, document-first legal-operations prototype with six screens, four local readiness controls and a launch-style interface. All client matters, clauses, synthetic source excerpts, permissions, signatures, messages and cost cohorts are fictional or synthetic. Four attributed public court opinions and three public guidance documents are research evidence, not client records or legal advice. There are no live iManage, Outlook, Teams, Billing, SPM or Client Room connections, real model calls or production permission service. The AI Controls workspace and local draft reviewer simulate firm policy; they do not authenticate, configure or call a provider.

The application uses local browser storage keys `meridian.matter.v1` and `meridian.production.v1`. A normal local draft review can write `meridian-demo-review` to this tab's session storage; that record is explicitly unsigned, undelivered and not durable evidence. Users control their local demo state. `?render=1` ignores saved state and suppresses writes. Do not enter real client documents or sensitive information into this concept demo.

The current source has 59 left-rail controls and 15 destinations across six screens. Local Chromium acceptance passed 390 navigation checks, 53 evidence/policy checks, 186 original browser checks, 261 matter-card checks and 93 responsive checks. These are local checks, not newly executed checks of the public host. Mobile layout was checked in Chromium; Safari and screen-reader behavior remain untested. Hosted route matching, generated sitemap/robots documents, caching, HTML enrichment and any new domain still need checks on the actual deployment. The public host remains the earlier checkpoint until an explicitly authorized publication.

## Verify the archive

Keep this guide, the ZIP and its adjacent `.sha256` file together. From the download directory:

```bash
sha256sum -c meridian-web-deployment.sha256
unzip -t meridian-web-deployment.zip
```

To rebuild this archive from the same saved source on a machine with Python 3 and the project's Git history:

```bash
git checkout a72039ab7e7f72c2dbd515c3b61a08fc92a9bd2f
python3 package_web_deployment.py --output-dir /tmp/meridian-web-delivery
```

The packaging script rebuilds from `git archive HEAD` with `python3 build_static.py`, verifies the reviewed export bytes and creates a deterministic ZIP. It does not modify the stored hosted configuration or publish the website.
