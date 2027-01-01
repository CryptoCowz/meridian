#!/usr/bin/env python3
"""Publish reviewed gamification campaign assets. Synthetic data; no live legal calls."""
from pathlib import Path
import html
import json
import re
import shutil
import sys
from public_metadata import metadata_tags, inject_metadata
from cache_bust import bust_file

ROOT = Path(__file__).resolve().parent
DELIVERY = Path('/home/ubuntu/meridian-delivery/gamification-marketing')
VIDEOS = Path('/home/ubuntu/meridian-delivery/gamification-videos')
SOURCE = ROOT / 'resource-hub' / 'marketing'
OUT = ROOT / 'dist' / 'marketing'
EPISODES = [
    ('01', 'readiness-over-clicks', 'Readiness over clicks', 'The five-stage practice mission, source discipline and the human review gate.', '01-readiness'),
    ('02', 'uncertainty-is-a-skill', 'Uncertainty is a skill', 'Correct abstention, source permissions and the difference between confidence and evidence.', '02-uncertainty'),
    ('03', 'governed-missions', 'Governed missions', 'Governed AI, cooperative practice and a four-week read-only-to-exit buyer pilot.'),
]

def public_campaign():
    page = (DELIVERY / 'marketing/index.html').read_text()
    page = page.replace('href="../../gamification-videos/final/', 'href="../media/marketing/mission-readiness/videos/')
    page = page.replace('data-master="../../gamification-videos/final/', 'data-master="../media/marketing/mission-readiness/videos/')
    page = page.replace('href="../toolkit/', 'href="toolkit/').replace('href="../LICENSE.txt"', 'href="../LICENSE"')
    page = page.replace('href="https://semajhtims.com/meridian/pilot.html"', 'href="../pilot.html"')
    page = page.replace('href="https://semajhtims.com/meridian/resources/"', 'href="../resources/"')
    page = page.replace('href="https://semajhtims.com/meridian/"', 'href="../"')
    page = page.replace('Earlier public prototype', 'Open Today prototype')
    page = page.replace('CAMPAIGN 01 / DEC 2026', 'LIVE CAMPAIGN / DEC 2026')
    page = page.replace('href="../LICENSE.txt"', 'href="../LICENSE"')
    pattern = r'<a download="" href="([^"]+-master-16x9\.mp4)"><a download="" href="([^"]+-social-9x16\.mp4)">Vertical 9:16 cut <span aria-hidden="true">↗</span></a><a href="([^"]+-transcript\.md)">Timestamped transcript <span aria-hidden="true">↗</span></a>Download supplied MP4 <svg aria-hidden="true"><use href="#i-download"></use></svg></a>'
    def video_links(m):
        master, social, transcript = m.groups()
        social_transcript = '../media/marketing/mission-readiness/captions/' + social.rsplit('/', 1)[1][:-4] + '-transcript.md'
        return f'<a download="" href="{master}">Download MP4 <span aria-hidden="true">↓</span></a><a download="" href="{social}">Vertical 9:16 cut <span aria-hidden="true">↗</span></a><a href="{transcript}">Landscape transcript <span aria-hidden="true">↗</span></a><a href="{social_transcript}">Vertical transcript <span aria-hidden="true">↗</span></a>'
    page, count = re.subn(pattern, video_links, page)
    assert count == 3, count
    old_paragraph = 'The existing Meridian demo is document-first, synthetic and local. The professional-mission gamification shown here is implemented locally. The public website still serves the earlier December 27 release; hosting this new version requires a separate release decision.'
    assert old_paragraph in page
    page = page.replace(old_paragraph, 'The public Meridian demo is document-first, synthetic and local. The professional-mission gamification shown here is implemented and published with this release. Readiness remains a human decision; local practice signals are not production approvals, security certifications or legal competence.')
    old_video = 'Three final 16:9 masters and three vertical social cuts are delivered separately. Serve the coordinated delivery folder locally to play them here. All six have stereo audio and native SRT/VTT sidecars; their packaging and playback were verified on December 30.'
    assert old_video in page
    page = page.replace(old_video, 'Three final 16:9 masters and three vertical social cuts are ready to watch. All six have stereo audio, burned-in captions, optional embedded English captions and downloadable SRT/VTT sidecars with timestamped transcripts. Playback is on demand; nothing loads until you select Play.')
    page = re.sub(r'Final master delivered outside the marketing ZIP[^<]+', 'Final master ready. Select Play to watch with optional English captions.', page)
    page = re.sub(r'Developer handoff / delivered video paths \+ accessibility.*?</details>', '<details class="production-paths"><summary>Video, captions and accessibility handoff</summary><p>Download each landscape master or vertical cut below. All caption sidecars, timestamped transcripts and the portable marketing toolkit are linked here. No autoplay or remote media is loaded. The interface is an original Meridian design inspired by mission consoles, not an official SpaceX product or logo.</p></details>', page, flags=re.S)
    page = page.replace('<details class="production-paths"><summary><details class="production-paths"><summary>', '<details class="production-paths"><summary>')
    page = page.replace('</p></details></details>', '</p></details>')
    page = page.replace('LOCAL MISSION RELEASE', 'PUBLISHED MISSION RELEASE')
    page = page.replace('CAMPAIGN 01 / DEC 2026', 'PUBLISHED / DEC 30, 2026')
    page = page.replace('LOCAL RELEASE 01', 'PUBLIC RELEASE / DEC 30')
    page = page.replace('Implemented locally. Not an approval race.', 'Implemented and published. Not an approval race.')
    page = page.replace('The professional-mission gamification shown here is implemented locally.', 'The professional-mission gamification shown here is implemented and published.')
    page = page.replace('IMPLEMENTED / LOCAL', 'IMPLEMENTED / PUBLIC')
    page = page.replace('IMPLEMENTED / CAMPAIGN', 'PUBLISHED / CAMPAIGN')
    # Native captions stay optional: default off, enabled on request via accessible controls.
    page = page.replace('</body>', '<script defer src="assets/public-captions.js"></script>\n</body>')
    return page

def caption_controls():
    return '''/* On-demand public video previews. Optional captions default off. No network until Play. */
(function(){
'use strict';
document.querySelectorAll('video[data-master]').forEach(function(video){
 const card=video.closest('.video-card'), actions=card.querySelector('.video-actions'), status=card.querySelector('[data-video-status]');
 const captions=document.createElement('button');captions.type='button';captions.className='text-button';captions.textContent='Enable optional English captions';captions.setAttribute('aria-pressed','false');captions.dataset.optionalCaption='true';
 captions.addEventListener('click',function(){const track=video.querySelector('track');const enabled=track.track.mode!=='showing';track.track.mode=enabled?'showing':'hidden';captions.setAttribute('aria-pressed',String(enabled));captions.textContent=enabled?'Disable English captions':'Enable optional English captions';});
 actions.appendChild(captions);
 video.addEventListener('play',function(){if(status)status.textContent='Playing final master. Optional English captions and downloadable SRT/VTT are available. Human review remains the decision gate.';});
})}());\n'''

def public_toolkit():
    page = (DELIVERY / 'toolkit/index.html').read_text()
    page = page.replace('href="../marketing/', 'href="../').replace('href="../marketing"', 'href="../"')
    page = page.replace('href="../infographics/', 'href="../../media/marketing/mission-readiness/infographics/')
    page = page.replace('src="../infographics/', 'src="../../media/marketing/mission-readiness/infographics/')
    page = page.replace('href="../LICENSE.txt"', 'href="../../LICENSE"')
    page = page.replace('href="https://semajhtims.com/meridian/pilot.html"', 'href="../../pilot.html"')
    page = page.replace('href="https://semajhtims.com/meridian/resources/"', 'href="../../resources/"')
    page = page.replace('href="https://semajhtims.com/meridian/"', 'href="../../"')
    page = page.replace('Earlier public prototype', 'Open Today prototype')
    page = page.replace('COORDINATED LAUNCH / ALL LOCAL / NO PUBLISHING', 'PUBLISHED CAMPAIGN / DEC 30, 2026')
    page = page.replace('Video binaries are delivered separately; local download links become available when the files are supplied.', 'All six final videos, caption sidecars and timestamped transcripts are published in the <a href="../">public marketing page</a>. The full coordinated ZIP is available in the project Drive folder.')
    page = page.replace('MP4s are delivered outside this marketing ZIP.', 'All six final MP4s and the timestamped transcripts are linked from the campaign.')
    page = page.replace('NO PUBLISHING OR SHARING CHANGES PERFORMED', 'PUBLISHED DEC 30, 2026 / SYNTHETIC BOUNDARIES PRESERVED')
    page = page.replace('</main>', '<p class="license"><a href="../../downloads/meridian-gamification-marketing-package.zip" download>Download portable marketing package ↓</a> · <a href="../../downloads/meridian-browser-source-2026-12-30.zip" download>Download current browser source ↓</a></p></main>')
    return page

def main():
    if SOURCE.exists():
        if SOURCE.is_symlink():
            raise SystemExit('Refusing symlink marketing source')
        shutil.rmtree(SOURCE)
    SOURCE.mkdir(parents=True)
    shutil.copytree(DELIVERY / 'marketing/assets', SOURCE / 'assets')
    shutil.copytree(DELIVERY / 'toolkit', SOURCE / 'toolkit')
    shutil.copytree(VIDEOS / 'final', ROOT / 'resource-hub/media/marketing/mission-readiness/videos', dirs_exist_ok=True)
    shutil.copytree(DELIVERY / 'marketing/assets/captions', ROOT / 'resource-hub/media/marketing/mission-readiness/captions', dirs_exist_ok=True)
    (SOURCE / 'index.html').write_text(public_campaign())
    (SOURCE / 'toolkit/index.html').write_text(public_toolkit())
    bust_file(SOURCE / 'index.html')
    bust_file(SOURCE / 'toolkit/index.html')
    (SOURCE / 'assets/public-captions.js').write_text(caption_controls())
    handoff = (SOURCE / 'toolkit/captions-transcripts.md').read_text()
    handoff = handoff.replace('MP4 binaries are intentionally delivered outside the marketing ZIP. Keep `gamification-marketing/` and `gamification-videos/` as siblings under the delivery folder. The campaign uses relative local paths and never loads remote media or autoplays.', 'All six MP4 binaries, twelve caption sidecars and six timestamped transcripts are published at `/meridian/marketing/` and `/meridian/media/marketing/mission-readiness/`. The downloadable marketing ZIP contains the campaign, toolkit and captions; the full browser ZIP contains the entire published site. The portable offline coordination package remains in the Meridian project Drive folder. The campaign uses same-origin relative paths and never loads remote media or autoplays.')
    handoff = handoff.replace('`../../gamification-videos/final/', '`/meridian/media/marketing/mission-readiness/videos/')
    handoff = handoff.replace('`../../gamification-videos/captions/`', '`/meridian/media/marketing/mission-readiness/captions/`')
    (SOURCE / 'toolkit/captions-transcripts.md').write_text(handoff)
    (SOURCE / 'toolkit/executive-brief.md').write_text((DELIVERY / 'toolkit/executive-brief.md').read_text().replace('implemented locally', 'implemented and published').replace('separate local campaign', 'public marketing campaign').replace('local-release status', 'public-release status'))
    (SOURCE / 'README.md').write_text('# Meridian professional mission-readiness marketing\n\nPublished December 30, 2026. The campaign, toolkit, original infographics, three landscape masters, three vertical social cuts, twelve SRT/VTT caption sidecars and six timestamped transcripts are included in the public resource hub.\n\nThe six mechanics are implemented in the synthetic browser prototype. Practice is local; reset demo retains practice and audit; clear practice resets dependent gates and retains prior audit. No live legal connector, real legal-model call, client data or legal advice is included. The interface is an original Meridian design inspired by mission consoles, not an official SpaceX product or logo.\n\nSource-available materials, copyright © 2026 CryptoCowz, all rights reserved. See ../LICENSE.\n')
    shutil.copytree(DELIVERY / 'infographics', ROOT / 'resource-hub/media/marketing/mission-readiness/infographics', dirs_exist_ok=True)
    print(f'Public marketing source assembled: {SOURCE}')

if __name__ == '__main__':
    main()
