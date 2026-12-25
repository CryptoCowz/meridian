# Meridian — complete webserver package

<!-- guide-refresh-2026-12-24 -->

> **Historical snapshot — refreshed 24 December 2026.** The original dated record below is retained for provenance. Follow the current-release section and current guides for operation; legacy counts, root paths and four-screen descriptions must not be treated as current. The snapshot below describes an earlier root deployment and four-screen viewer. For current operation, use the updated deployment guide and the public subfolder `https://semajhtims.com/meridian/`; the current resource hub is `/meridian/guides/`. The nine masters use verified `video/mp4` responses and captions retain their appropriate text MIME types. The current `.htaccess` is folder-local and includes explicit 404 handling. The latest live release passed **172/172** checks, including changed guide bytes, static route behavior, responsive focus/pointer controls, sign-off gating and actual video playback. The legacy standalone `instructional-videos/index.html` viewer is not part of this release. Preserve this manual as deployment history; do not follow its obsolete root paths or claim its old counts for the current release. No connector, real legal model, credential store or production authorization is added by hosting.

## Current deployment supersedes this snapshot — 24 December 2026

**Current product:** SPA **v12 is the current body**; **v13 is a staged amendment**, never the operative version before human approval. The source document has 42 pages; displayed numbered excerpts end at page 12 (7.1/7.2 p.7; 7.3/7.4 p.8; 9.1 p.10; 10.2 p.11; 11.1 p.12; Exhibit A p.12). The scenario snapshot is **Wednesday 9 December 2026, 09:42:18 ET**, in a 09:00–11:00 ET decision window. Closing is 18 December 2026; access runs 09–18 December, ending at 23:59 ET.

The six screens are **Command, Matter Control, Flight Deck, Client Room, Evidence Library, and AI & Firm Controls**. Command is partner-first, with detailed source health on demand. The contextual rail is compact by default and expands through the persistent trust strip's **Navigation** control. The single synthetic-workspace trust strip includes buyer entry to [the pilot brief](../../pilot.html). Flight Deck handles sign-off, exception routing and audit export—not a duplicate drafting document. Client Room puts signing readiness and outstanding uploads before its collapsed activity history. Evidence Library offers an explicit clause/precedent comparison workflow and does not modify Atlas. AI Controls opens with three boundaries: **firm-owned server-held keys; no tenant data leaves in the synthetic prototype; human sign-off for every legal delivery**.

Meridian remains synthetic and self-contained. This is not live-connector, real-legal-model, credential-storage, migration, SOC 2, pricing or production-release proof. A **Week 1 read-only discovery pilot is proposed**, not completed work.

This ZIP contains the working static prototype, its companion instruction booklet, three instructional videos and their supporting materials. No build, database, Node.js, PHP or Python is required on the webserver.

## 1. Upload and extract

Upload `meridian-website-complete.zip` to the webserver. Extract it directly into the **public website root**, normally `public_html`, `www`, or your hosting provider's document root.

Keep the files and folders at the archive's relative paths. Do **not** create an extra nested folder that leaves the application inside `site/` or `meridian-website-complete/`. The website root must contain `index.html` directly.

```text
public website root/
  index.html
  demo.js
  document.js
  navigation.js
  production.js
  styles.css
  ... other application assets ...
  fonts/
  assets/
  instructional-videos/
    index.html
    02-version-and-consent.mp4
    03-validated-answers.mp4
    04-benchmark-uncertainty.mp4
    Captions/
    Guides/
    QA/
    ProductionSources/
    meridian-instructional-videos-complete.zip
  docs/
  SERVER_SETUP.md
```

No credentials or connector tokens are included. The package is synthetic and does not contain a production backend.

## 2. Test the website

Serve over HTTPS. Do not use a `file://` URL.

- `/` and `/index.html` should show the prototype.
- `/instructional-videos/` should show the video library and three playable videos.
- `/instructional-videos/02-version-and-consent.mp4` should return 200 and support video playback.
- A caption VTT should return 200 with MIME type `text/vtt`.
- A missing path such as `/missing-page` should return **404**, not the application HTML.

Desktop Chromium and the new phone/tablet Chromium reader layout are locally tested. Use the fixed bottom navigation on narrow screens. Safari and hosting-specific byte-range/playback behavior still require final device and network checks on your server.

## 3. Required static-server behavior

Do not add SPA/history fallback. Missing pages and assets must return 404. Allow GET and HEAD for the static website. A health endpoint is not part of this export.

No server-side redirects are required for the existing four local screens. Preserve relative asset paths.

### Apache example

For Apache with `.htaccess` enabled and `AllowOverride All`, the root `.htaccess` can contain:

```apache
DirectoryIndex index.html
Options -Indexes
AddDefaultCharset UTF-8
AddType text/vtt .vtt
AddType video/mp4 .mp4
```

No catch-all `RewriteRule` is needed. Ensure the host does not rewrite unknown paths to `index.html`. Apache normally returns 404 for missing files. If your host adds an SPA fallback, disable it.

### Nginx example

Insert these directives in the existing HTTPS `server { ... }` block. Adjust the web root to the actual directory on your server.

```nginx
root /var/www/your-site/public;
index index.html;
types {
    include /etc/nginx/mime.types;
    text/vtt vtt;
    video/mp4 mp4;
    application/zip zip;
    application/javascript js;
    text/css css;
}
location / {
    try_files $uri $uri/ =404;
}
```

No `try_files ... /index.html` SPA fallback should be used. Reload Nginx only after checking your configuration with `nginx -t`.

Check the actual `mime.types` include path on your host; the example uses the common Debian/Ubuntu path. Do not replace the host's complete MIME table with only a few custom types. H.264 MP4 files are already compressed; avoid recompressing them as HTML or JavaScript. VTT is a small UTF-8 text file and may use the host's normal text compression.

### Upload limits

The package contains archives, including a roughly 91 MB website ZIP and a 35 MB production-source archive. Your hosting/upload interface may have a lower upload limit. Decompress locally and upload the **extracted files** if needed; no PHP upload-size setting is required for serving these files.

### Caching and video delivery

For the quickest start, use the host's normal static-file delivery. HTTPS and byte-range support are recommended for large video playback. If you configure caching, avoid long-lived `immutable` caching for `index.html`, `/instructional-videos/index.html`, caption files and status/manifest files. Cache large media/font assets only after you have verified their URLs and future update strategy.

## 4. Permanent domain and preview metadata

The application retains its prior Manus deployment's canonical and Open Graph URL in `index.html` and `publishing-metadata.json`. Before promoting this website under a different permanent domain, update those values to that domain. The package intentionally does not guess your new domain or claim that your server has been deployed. Image-based social-preview metadata is not automatically configured for a new host.

## 5. Video and document links

`instructional-videos/index.html` includes three HTML5 video players and download links. Captions are **burned into the videos**; editable SRT and VTT are also supplied. No default native HTML caption tracks are enabled, preventing duplicate subtitle layers. VTT download links use the correct relative paths and require `text/vtt` MIME on the host.

Markdown files under `Guides/` are plain text downloads. Open them in a text editor; no Markdown renderer is required. Images and JSON evidence are supplied for inspection.

The complete media ZIP contains all **20 finalized instructional-delivery files**. `ProductionSources/meridian-instructional-videos-sources.zip` contains **127 source and production entries**. Both ZIP integrity checks passed before this website package was built.

## 6. Boundaries and application behavior

Meridian is a self-contained, document-first legal-operations **concept prototype**, not a production legal product. All matters, clauses, signatures, source excerpts, permissions and cost cohorts are synthetic or fictional. No live iManage, Outlook, Teams, Billing, SPM or Client Room connections, authenticated permission backend or real legal model calls are included.

The prototype stores user-controlled demo state in browser storage keys `meridian.matter.v1` and `meridian.production.v1`. It is not durable server evidence or signed execution evidence. `?render=1` ignores saved state and suppresses writes. Do not enter real client documents or sensitive information.

GO/VERIFIED indicators are not legal-release permission or legal certification. The benchmark is illustrative synthetic calibration, not measured legal-market data. The videos explain local behavior and identify production dependencies; they do not certify legal correctness or production readiness.

No Manus publication, stored routing change, connector activation or new checkpoint is performed by this ZIP. Packaging the site is distinct from deploying or publishing it.
