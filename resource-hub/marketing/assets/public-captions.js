/* On-demand public video previews. Optional captions default off. No network until Play. */
(function(){
'use strict';
document.querySelectorAll('video[data-master]').forEach(function(video){
 const card=video.closest('.video-card'), actions=card.querySelector('.video-actions'), status=card.querySelector('[data-video-status]');
 const captions=document.createElement('button');captions.type='button';captions.className='text-button';captions.textContent='Enable optional English captions';captions.setAttribute('aria-pressed','false');captions.dataset.optionalCaption='true';
 captions.addEventListener('click',function(){const track=video.querySelector('track');const enabled=track.track.mode!=='showing';track.track.mode=enabled?'showing':'hidden';captions.setAttribute('aria-pressed',String(enabled));captions.textContent=enabled?'Disable English captions':'Enable optional English captions';});
 actions.appendChild(captions);
 video.addEventListener('play',function(){if(status)status.textContent='Playing final master. Optional English captions and downloadable SRT/VTT are available. Human review remains the decision gate.';});
})}());
