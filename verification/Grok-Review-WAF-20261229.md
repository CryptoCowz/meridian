# Independent WAF review request — Meridian, December 29, 2026

## Purpose

Please review the evidence below and assess whether any Meridian client-side request behavior, request headers, server rule or edge-security interaction could explain intermittent HTTP 465 Access Denied responses on the resource library. Give a concise second opinion with evidence and clearly separate confirmed facts from hypotheses. This is a diagnostic review, not authorization to modify the live site.

## Confirmed facts

- Public site: https://semajhtims.com/meridian/ ; resource library: https://semajhtims.com/meridian/resources/ .
- Published source commit: `4dcd42852a88de3bf102ee2a9b79323cedc8e755` in https://github.com/CryptoCowz/meridian .
- All 43 changed/new release files were transferred. The 32,122,020-byte video-series archive matched the source by FTP SHA-256.
- The latest full live comparison matched 151 of 152 browser assets; the only mismatch is the known, unreferenced historical `styles.css`. LICENSE was separately verified.
- On December 29, homepage and LICENSE returned 200 and source-matching bytes while resource-library requests returned 465. A later real Chromium navigation to the resource library returned 200.
- The blocked body explicitly states: “It seems that something in your recent request triggered our website’s security system.” This is an explicit host security-system response, not Meridian HTML, a 404, authentication or a MIME fault.
- Two captured blocked request IDs are `7886787c-43dd-4834-afc1-f138a455ba74` and `c2c7fa63-9ced-4084-a701-8025e2449334`. Each blocking response has fresh no-store headers and its own request ID.
- The verifier used GET requests without bodies or query strings when blocked. Blocking is intermittent, including after five-minute cooldowns.
- No administrative host/WAF logs or rule configuration were inspected. Only FTP access was previously supplied and temporary credentials were removed. No hosting security configuration was changed.

## Client-side findings

`resources/app.js` is a small local filter. It does not use fetch, XMLHttpRequest, sendBeacon, WebSocket, EventSource, forms or custom headers. It changes the `q` URL query parameter through `history.replaceState`, but that alone does not issue a server request. A reload of a search URL could include arbitrary search text in a later GET; this was not the case in the captured root-library 465 responses.

The library contains nine MP4 elements with `preload="metadata"`. Real headless Chromium captured a 200 library navigation followed by nine simultaneous GET requests with `Range: bytes=0-`. Requests had normal browser-generated User-Agent, Referer and Chromium client-hint headers. The test source IP was `45.171.48.182`; a real user's IP and browser may differ. No Meridian custom request-header manipulation was found.

The deployed `.htaccess` contains MIME declarations, legacy redirects, DirectoryIndex and Options -Indexes. It contains no WAF/security directives. The actual Access Denied page occurs before the library body is served.

## Questions for the independent reviewer

1. Does the nine-player metadata burst plausibly create a false-positive security or rate pattern? Is `preload="none"` the safest improvement, and what trade-offs should be documented?
2. Could Referer, client-hint headers, Range requests, session cookies, URL search state or the site's previous legacy redirects be implicated by any rule pattern? Identify what remains unproven.
3. What specific host logs, security events and request fields would distinguish a rate rule, WAF keyword/signature rule, bot challenge, IP rule or other policy? Correlate the captured request IDs and timestamps.
4. Is there any content in the library HTML that looks like an automated-input or SQL-pattern false positive, despite ordinary GET requests? Do not confuse documentation about SQL or security with an actual attack payload.
5. Recommend a minimally invasive verification plan and a proposed security-rule change for the site owner to review. Do not disable the WAF, add broad IP exemptions or claim a fix without host-side confirmation.

## Evidence files

- `http465-pattern-analysis-20261229.md`: latest analysis, including corrected test interpretation and limitations.
- `live-status-20261229.json`: homepage/license success and expanded resource-library Access Denied response.
- `resource-library-browser-headers-20261229.json`: real Chromium request capture.
- `http465-host-diagnostics-20261227.json`: earlier path, status and header evidence.
- `library/index.html`, `library/app.js`: exact deployed library client.
- `htaccess-template.txt`: saved root hosting template; not proof of additional provider-owned WAF rules.

All included Meridian material is proprietary, source-available and shared solely for this authorized collaborative diagnostic review. No team sharing, credential access or site modification is authorized by this package.

## Requested response

Return a prioritized diagnosis with confidence levels, proposed owner-reviewable rule/log checks, any low-risk client optimization, and a verification plan. Mark unresolved hypotheses explicitly. Do not treat successful later requests as proof that the WAF issue is permanently resolved.
