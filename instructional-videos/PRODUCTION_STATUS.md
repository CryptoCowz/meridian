# Instructional-video status — 17 December 2026

Scope resolved from four production gaps: videos 2 Version/consent, 3 Validated answers, 4 Benchmark uncertainty.

Finished first render in /home/ubuntu/meridian/instructional-videos/rendered:
- 02-version-and-consent.mp4 86.23 s
- 03-validated-answers.mp4 90.75 s
- 04-benchmark-uncertainty.mp4 95.83 s
All 1920x1080,30fps,H264,AAC48kHzmono. Three SRT/VTT pairs. Voice Charon. Measured durations match narration source and encoded first audio contains complete narration (STT successful).

Pending final QA repairs:
1. Actual normal-playback AI analysis identified apparent click on Align before narrated Approve clause 7.3. Actual approval was done programmatically before captures. Capture now needs real clause button click then .md-primary-action approval before versions stage hold; add one real clause approval image.
2. Caption final passage breaks 'and durable signed' then 'audit receipts'. Rephrase cues grouping at punctuation, earlier limit10words, comma threshold55chars to avoid phrase split. Re-render all3.
3. verify_series.py line29 has a bad m.group(1).split(':') helper call; remove, use start=seconds(a). Only the later a/b split used. Verification rerun incomplete due this bug.
4. contactsheet/zip/finaldelivery not yet completed. Normal-playback QA only first video; other2 same verified pipeline.
5. README/storyboard state21realstates, now23 after actual clause screenshot added; change21→23.
6. capture.pyv4 nowincludesreturned hold (21statesbeforeclause extra).

All jobs complete; no current encoding process. Workspacegitcleanatinitial; instructional-videosuntracked only, no appcodechanges, no publishing orrouteschanges. Userrequestedinstructionalvideos; avoid rerunningexistingapp244/186testsunnecessary.

Final guideVIEWING_GUIDE.mddonewithchaptersandall3video/captionlinks. README.mdproductiondocsdone. storyboard.mdactualdurationsupdated. Sources tozipincludeassets/audio/captions/scripts/manifests/readme,excludeframe-v*.pngandqa*.png. CopyfinalMP4/SRT/VTT/guide/contactsheetto/home/ubuntu/meridian-delivery/instructional-videos/.

Production source commit e3f9a9e1d10136e1e5da745959a0be58524cc366. All synthetic/local; no live legal-serviceconnectors/models/signedevidence/legalcorrectnessclaims.
