# Meridian — live publication and HTTP 465 diagnosis: December 27, 2026

## Outcome

The December 27 release is live at https://semajhtims.com/meridian/ and https://semajhtims.com/meridian/resources/. The HTTP 465 Access Denied condition has largely cleared: paced, uncached canonical HTTPS requests returned current content and successful asset responses. A later hub request was blocked again, so recovery is intermittent rather than guaranteed. No Meridian files or hosting security configuration were changed during troubleshooting.

The public browser source remains at GitHub commit `4dcd42852a88de3bf102ee2a9b79323cedc8e755`.

## Troubleshooting evidence

At 18:48 UTC, the homepage returned HTTP 200 with 94,524 decoded bytes, `text/html`, Brotli encoding, a fresh ETag, `Age: 0`, and a request ID. LICENSE returned HTTP 200 with the selected proprietary license. The www homepage also returned 200. The social-preview image returned 200 as `image/png`, 217,797 bytes. An unknown route returned 404. A later no-parameter hub request returned 465 again at 14:03 EST.

The paced full check then downloaded and compared 152 exported assets. Of those, 151 matched the source byte-for-byte. The only exception was the known unreferenced historical `styles.css`. LICENSE was separately verified. The maintainer-only `build_benchmark.py` is intentionally excluded from the browser export. All nine MP4 byte-range tests passed with HTTP 206, 1,024-byte bodies, correct Content-Range headers and `video/mp4`. All 12 caption files matched their local bytes. All five current page/reader canonical, social and license metadata checks passed. An unknown route returned 404. The hub's December 27 exact-byte identity was verified earlier; a fresh hub request was blocked again.

The initial full media verifier omitted Range headers, which produced false negatives. Those nine tests were rerun correctly and passed. The report preserves the audit trail, including obsolete duplicate results; do not interpret those duplicates as current playback defects.

## Diagnosis and boundaries

The evidence distinguishes an intermittent host/edge request rejection from a deployment or routing defect. Some requests were blocked with a small Access Denied response while a concurrently successful image response had normal origin metadata. Meridian's actual pages, license, metadata, archive and canonical resources worked on subsequent requests. Accumulated HTTP probes and archive downloads preceded the limiting condition.

No server-side firewall, WAF, security policy or traffic-log configuration was inspected. The previous credentials permitted FTP publishing, not administrative access to Network Solutions security settings. Removing those temporary credentials also removed the ability to download host logs or security configuration. There is no evidence to identify the exact block rule, source-IP rule, event or vendor-owned security layer.

If host-level review is required, administrative access or an export of the relevant security/WAF settings and request/security logs is needed. Useful evidence includes the source IP `45.171.48.182`, affected UTC timestamps, request IDs and the captured 465 response. No rules should be weakened or IP exemptions added merely to accommodate a verifier; any proposed change requires an explicit security review. Network Solutions' [VPS/dedicated-server guidance](https://www.networksolutions.com/help/article/best-practices-vps-and-dedicated-servers) describes WAF and traffic-hardening controls but does not establish that the shared account uses any specific rule set.

## Publication and backup

The complete upload receipt records 43/43 changed/new files; 110 unchanged assets were retained. The 43-file pre-publication backup was downloaded and verified. The 32,122,020-byte video-series ZIP was retrieved over FTP and matched its source by SHA-256: `4f5ea601d916bd99c0ef19bd5472094599030940b7bac61a189281d91b652dd`. The temporary empty `guides/.htaccess` test file was deleted; no previous file existed there. Root hosting configuration was not altered.

Legacy `/guides/` still returns a browser-compatible HTTP 200 index rather than the intended HTTP 301; historical nested guide media returns 404. Canonical `/resources/` paths work. This is a documented Network Solutions limitation, not evidence of successful server-side redirects.

Evidence: [HTTP diagnostics](/home/ubuntu/meridian/verification/http465-host-diagnostics-20261227.json), [full public file/check record](/home/ubuntu/meridian/verification/network-solutions-public-release-verification-20261227.json), [complete upload receipt](/home/ubuntu/meridian/verification/network-solutions-release-upload-20261227.json), and [pre-publication backup manifest](/home/ubuntu/meridian/.meridian-deploy-backup-20261227/backup-manifest.json).

## Drive deliverables

The Meridian Project and the inspected meridian-prototype subfolder remain owner-only. These verified deliverables were uploaded without changing sharing:

- [License](https://drive.google.com/file/d/1QY3-eqgy1Ew-yKKpIQR2AFnR6qw5F8AI/view?usp=drivesdk)
- [December 27 prototype ZIP](https://drive.google.com/file/d/11NXMy9WZFjimpmFb7SMdYi_srW6GykKQ/view?usp=drivesdk)
- [December 27 handoff Google Doc](https://docs.google.com/document/d/1FAhlRZRK3W_5YHy1l2dcn_Et8QuKR2_HzeG5JZ7bkYQ/edit?usp=drivesdk)

No recipient email addresses have been supplied, so team-editor sharing has not been expanded.
