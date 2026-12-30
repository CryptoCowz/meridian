# HTTP 465 pattern analysis — December 29, 2026

## Observed pattern

The December 29 live-status file contains three requests from the same verification environment and client session. The homepage and LICENSE returned HTTP 200 with current source-matching bytes. The resource library returned a small HTTP 465 Access Denied page. A subsequent resource-library request also returned 465 and supplied its own distinct request ID. This does not demonstrate IP-wide blocking: other paths still succeed, and that alone does not distinguish IP filtering from path-, method-, body- or rule-specific filtering.

The 465 response is `text/html; charset=utf-8`, has `no-store, no-cache` controls, a fresh Set-Cookie request_id, matching X-Request-ID and an Access Denied HTML body. It is not the Meridian 404 page or Meridian HTML. Earlier December 27 captured 465 responses were 4,224 bytes; the repeated December 29 response has the same size, supporting a common blocking-page signature. A hash comparison against an original full December 27 465 body was not available because that record saved only the length.

## Explicit security-system response

The second December 29 capture exposed the complete visible Access Denied page. It explicitly states: “It seems that something in your recent request triggered our website’s security system.” It also says: “Various actions can cause this block, such as submitting specific words or phrases, executing a SQL command, or sending improperly formatted data.” Those are generic examples in the vendor page, not evidence that any occurred. Each blocked response includes a distinct Request ID and asks the visitor to contact the site owner with that identifier.

The two December 29 block captures had request IDs `7886787c-43dd-4834-afc1-f138a455ba74` and `c2c7fa63-9ced-4084-a701-8025e2449334`. These IDs vary per request; they do not identify an IP or block rule. All observed requests were ordinary GET requests without a body. A safe GET of the resource-library page being blocked despite successful homepage/LICENSE requests is therefore a strong case for requesting a host-side review of a likely false-positive security rule or traffic policy.

## Earlier-correlation limits

December 27 full verification ran from 18:50:21 to 19:02:20 UTC. Many uncached file/media requests succeeded during that pass, with intermittent 465 blocks. A 465 returned for the hub immediately before the full pass, then numerous assets passed. A later hub-only request at approximately 19:03 UTC returned 465 while earlier paced requests had succeeded. The status at 07:54–07:56 UTC on December 29 shows the same mixed success/block pattern in a much smaller sample.

There is insufficient evidence to establish a fixed cooldown, regular interval, exact request-count threshold or a stable resource-directory-only rule. The sample does not include resource request IDs from December 27 or complete edge logs. Successful HTML had origin caching metadata and fresh Age:0; blocked pages explicitly disable caching. This is evidence of a different upstream response, not proof of a particular vendor firewall.

## Practical interpretation

The observed pattern is consistent with intermittent request-level filtering or throttling at the hosting/edge layer, while the files remain accessible through other successful requests. It is not a demonstrated redirect, authentication, MIME, application-routing or missing-upload fault. Request pacing and avoiding cache-busting parameters reduced but did not eliminate the issue.

## Evidence needed for exact root cause

Capture every request's timestamp, path, method, headers, source IP and full response body/request ID. Correlate with host WAF/security logs for the same timestamps. Host administrative access or a support-provided rule and log export is required; the current FTP-only access has been removed. Do not disable WAF or add broad IP exemptions based only on this evidence.

## Client-side request and header inspection — added December 29

The resource library was inspected at source level and with Chromium. `resources/app.js` performs local text/category filtering only. It uses `history.replaceState` to update the `q` query parameter, which is a client-side URL-state change, not a network request. The library HTML has no AJAX calls, fetch requests, forms, tracking beacons, external media hosts or custom request-header manipulation. It has 111 distinct links and references its same-origin stylesheet and script. Search text is not transmitted by the filtering code; if a visitor reloads a URL containing a search string, that string can appear in the next navigation URL, but this was not the cause of the captured root-resource 465 response, which had no query string.

The nine MP4 elements use `preload="metadata"`. A real headless Chromium navigation to the public library returned HTTP 200 and generated nine simultaneous GET requests with `Range: bytes=0-` to the instructional and marketing videos. All nine were observed with normal browser-generated `Referer`, `User-Agent`, `sec-ch-ua`, `sec-ch-ua-mobile` and `sec-ch-ua-platform` headers. Meridian did not add custom security-sensitive headers. This is a notable initial-load request burst, not proof of the blocking cause. The root page itself was successfully delivered in this capture; no WAF rule or response rule was changed.

The local `.htaccess` contains MIME mappings, legacy redirects, DirectoryIndex and disabled directory indexing. It contains no security/WAF directives. Because the real 465 is an Access Denied security-system page and occurs before the Meridian body is served, this client inspection cannot by itself explain that block. A managed edge WAF may also consider session cookies, source IP, prior requests, bot fingerprints or other server-side events unavailable in client-side captures. Exact attribution still requires host security logs correlated with request IDs.

Captured browser evidence: `verification/resource-library-browser-headers-20261229.json`. If reducing the initial media burst becomes a goal, changing the nine players to `preload="none"` is a low-risk optimization for later consideration; it is not an approved security-rule fix and has not been applied.
