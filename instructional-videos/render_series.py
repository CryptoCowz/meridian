#!/usr/bin/env python3
"""Assemble three instructional lessons from actual UI states and generated narration."""
from pathlib import Path
import json, re, subprocess, textwrap, wave, struct
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'rendered'
OUT.mkdir(exist_ok=True)
FPS = 30
INTRO, GAP, OUTRO = 0.35, 0.25, 0.80

PASSAGES = {
 2: [
 'Version and consent is readiness gap two. This walkthrough uses synthetic Project Atlas data. In Readiness, open Version and consent. The goal is one approved agreement version, one aligned board record, and one matching signing set.',
 'The board record, B C double-oh-two, references v eleven. The current agreement body is v twelve, while v thirteen stages the approved three-times fee cap. The signature set also starts at v twelve. These are explicit version conflicts, not cosmetic labels.',
 'Approve clause seven point three first. Then align the board record to v thirteen and record board approval. Alignment alone is not enough. Meridian keeps consent review separate from the execution set.',
 'Next, start the v thirteen signing set. A second click confirms the restart, because the local signature pages will be superseded. The count resets to zero. Upload eight fresh pages. The consent and page-count gates update.',
 'Gap two is now verified in the local harness. The signature pages are demonstrations, not signed execution evidence. Production needs authenticated consent records, server-side permissions, and durable signed audit receipts.'
 ],
 3: [
 'Validated answers is readiness gap three. This walkthrough uses synthetic Project Atlas data and the local deterministic evaluator. It does not call a live model. In Readiness, open Validated answers.',
 'Run the default data-breach liability question. The result is supported, with S one, S two, and S three. Three sources were checked, three were valid, and no unsupported claims were recorded. That is not legal certification.',
 'Select S three to call the linked economics material. Context helps navigation. In production, every citation must resolve to the exact authorized source revision and evidence excerpt. A UI role must never expand access.',
 'Now ask for the regulatory outside date. The result abstains because the local excerpt is incomplete. An unknown question also abstains. A client-safe request without authorized evidence returns no client source. An abstention withholds an unsupported answer. It does not invent a missing legal answer.',
 'Run the supported scenario again and approve source review. Gap three is now verified. Production still needs authenticated retrieval, a validated evaluation set, and claim-level evidence validation.'
 ],
 4: [
 'Benchmark uncertainty is readiness gap four. This walkthrough uses a synthetic closed-matter cohort. In Readiness, open Benchmark uncertainty. These costs are illustrative calibration, not measured legal market data.',
 'The default cohort matches New York, Series B preferred financing, a share purchase agreement, the two hundred fifty to seven hundred fifty thousand dollar fee band, and closed status. Thirty-two records produce twenty-four matches after exclusions.',
 'Run the uncertainty analysis. Median fee is four hundred fifty-five thousand dollars, with a ninety-five percent interval from four hundred one to four hundred ninety-seven thousand. The five hundred twelve thousand forecast is P eighty-three, with interval P sixty-five to ninety-six. The four hundred ninety-eight thousand scenario is P seventy, with interval P fifty-two to eighty-seven.',
 'Open cohort audit to inspect matched identifiers, removed outliers, and the bootstrap method. Switch to Include outliers and rerun. The previous review is invalidated. Return to default, rerun, and record the uncertainty review.',
 'Gap four is now verified. These percentile-bootstrap intervals describe uncertainty in this synthetic sample, not a guarantee of future fees. Production requires governed cohort data, real cost categories, and monitored coverage.'
 ]
}

SCENES = {
 2: [(0,'conflicts'),(3,'Approve clause','clause'),(3,'Then align','stage'),(3,'record board approval','approved'),(4,'second click','confirm'),(4,'count resets','reset'),(5,'Gap two','verified')],
 3: [(0,'questions'),(2,'Run the default','supported'),(3,'Select S3','citation'),(4,'Now ask','missing'),(4,'An unknown question','unknown'),(4,'A client-safe request','client'),(5,'Run the supported','supported'),(5,'Gap three','verified')],
 4: [(0,'cohort'),(3,'Run the uncertainty','results'),(4,'Open cohort audit','audit'),(4,'Switch to Include','changed'),(4,'Return to default','returned'),(5,'Gap four','verified')]
}

TITLES = {2:'02 · VERSION & CONSENT', 3:'03 · VALIDATED ANSWERS', 4:'04 · BENCHMARK UNCERTAINTY'}
FINAL_NAMES = {2:'02-version-and-consent',3:'03-validated-answers',4:'04-benchmark-uncertainty'}


def norm(s):
 return re.sub(r'[^a-z0-9]', '', s.lower())


def display(s):
 s = re.sub(r'\bBC\s*0*2\b','BC-002',s,flags=re.I)
 s = re.sub(r'\bV\s*(11|12|13)\b',r'v\1',s,flags=re.I)
 s = re.sub(r'\bS\s*(one|two|three)\b',r'S\1',s,flags=re.I)
 s = s.replace('Sone','S1').replace('Stwo','S2').replace('Sthree','S3')
 s = re.sub(r'\bP\s+(eighty-three|sixty-five|ninety-six|seventy|fifty-two|eighty-seven)\b',lambda m:{'eighty-three':'83','sixty-five':'65','ninety-six':'96','seventy':'70','fifty-two':'52','eighty-seven':'87'}[m.group(1)],s,flags=re.I)
 s = re.sub(r'\bdata breach\b','data-breach',s,flags=re.I)
 s = re.sub(r'\bpage count\b','page-count',s,flags=re.I)
 s = re.sub(r'\boutside date\b','outside-date',s,flags=re.I)
 s = re.sub(r'\bthree times\b','3×',s,flags=re.I)
 s = re.sub(r'\bGap (two|three|four)\b',lambda m:{'two':'2','three':'3','four':'4'}[m.group(1)],s,flags=re.I)
 s = re.sub(r'\bclose cohort\b','closed-matter cohort',s,flags=re.I)
 return s


def source_json(n):
 p=next((ROOT/'audio').glob(n+'_transcription_*.json'))
 return json.loads(p.read_text())


def timeline(video):
 all_words=[]
 passages=[]
 offset=INTRO
 for i,text in enumerate(PASSAGES[video],1):
  name=f'v{video}-{i:02d}'
  with wave.open(str(ROOT/'audio'/f'{name}.wav'),'rb') as w:
   duration=w.getnframes()/w.getframerate()
  src=source_json(name)
  words=src['words']
  if not words:
   raise ValueError('Missing actual word timestamps: '+name)
  passages.append({'id':name,'text':text,'start':offset,'speech_start':offset+words[0]['start'],'end':offset+duration,'duration':duration})
  all_words.extend([{'text':display(w['text']),'start':offset+w['start'],'end':offset+w['end'],'passage':i} for w in words])
  offset+=duration+GAP
 return all_words, passages, offset+OUTRO-GAP


def marker(words,passage,needle,last=False):
 q=[norm(w) for w in needle.split()]
 for i in range(len(words)-len(q)+1):
  if all(words[i+j]['passage']==passage for j in range(len(q))) and [norm(words[i+j]['text']) for j in range(len(q))]==q:
   if not last:return words[i]['start']
   target=words[i]['start']
 if last and 'target' in locals():return target
 raise ValueError(f'Cannot locate visual marker: {needle}, passage {passage}')


def cues(words,end):
 out=[]; current=[]
 for w in words:
  current.append(w)
  text=display(' '.join(w['text'] for w in current))
  sentence=w['text'][-1] in '.?!'
  pause=(w is not words[-1] and words[words.index(w)+1]['start']-w['end']>0.45)
  phrase=len(current)>=6 and len(text)>=55 and w['text'][-1] in ',.;:?!'
  limit=len(current)>=10 or len(text)>75
  if sentence or pause or phrase or limit:
   out.append(current); current=[]
 if current:out.append(current)
 for group in out:
  text=display(' '.join(w['text'] for w in group))
  if len(group)>18 or len(text)>95 or len(textwrap.wrap(text,width=95,break_long_words=False))>3:
   raise ValueError('Caption exceeds three-line reading constraint: '+text)
 result=[]
 for group in out:
  text=display(' '.join(w['text'] for w in group))
  start=max(0,group[0]['start']-0.05)
  idx=words.index(group[-1])
  next_start=words[idx+1]['start']-0.05 if idx+1<len(words) else end
  stop=min(next_start,group[-1]['end']+0.32)
  stop=max(start+0.65,stop)
  result.append({'start':start,'end':stop,'text':text})
 return result


def stamp(t,comma=False):
 ms=round(t*1000); h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
 return f'{h:02}:{m:02}:{s:02}'+((',' if comma else '.')+f'{ms:03}')


def write_captions(captions,video):
 with (OUT/(FINAL_NAMES[video]+'.srt')).open('w') as f:
  for i,c in enumerate(captions,1):
   f.write(f'{i}\n{stamp(c["start"],True)} --> {stamp(c["end"],True)}\n{c["text"]}\n\n')
 with (OUT/(FINAL_NAMES[video]+'.vtt')).open('w') as f:
  f.write('WEBVTT\n\n')
  for i,c in enumerate(captions,1):
   f.write(f'{i}\n{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}\n\n')


def make_audio(video,passages,duration):
 rate=24000
 out=OUT/(FINAL_NAMES[video]+'-narration.wav')
 with wave.open(str(out),'wb') as dst:
  dst.setnchannels(1);dst.setsampwidth(2);dst.setframerate(rate)
  dst.writeframes(b'\0'*round(INTRO*rate)*2)
  for i,p in enumerate(passages):
   with wave.open(str(ROOT/'audio'/f'{p["id"]}.wav'),'rb') as src:
    if src.getframerate()!=rate or src.getsampwidth()!=2 or src.getnchannels()!=1:
     raise ValueError('Unexpected source format')
    dst.writeframes(src.readframes(src.getnframes()))
   dst.writeframes(b'\0'*round((GAP if i<len(passages)-1 else OUTRO)*rate)*2)
  actual=dst.tell()/rate
  if abs(actual-duration)>0.04:raise ValueError(f'Audio drift {actual} vs {duration}')
 return out


def render_caption(frame,text):
 band=104; canvas=frame.copy()
 overlay=Image.new('RGBA',(1920,1080),(0,0,0,0));draw=ImageDraw.Draw(overlay)
 draw.rectangle((0,976,1920,1080),fill=(4,14,23,238))
 draw.line((0,976,1920,976),fill=(48,86,107,255),width=2)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',27)
 lines=textwrap.wrap(text,width=95,break_long_words=False)
 if len(lines)>3:raise ValueError('Caption too long: '+text)
 widths=[draw.textbbox((0,0),line,font=font)[2] for line in lines]
 if max(widths)>1760:raise ValueError('Caption too wide')
 total=len(lines)*31
 y=976+(104-total)//2
 for line in lines:
  w=draw.textbbox((0,0),line,font=font)[2];draw.text(((1920-w)/2,y),line,font=font,fill='white');y+=31
 return Image.alpha_composite(canvas.convert('RGBA'),overlay).convert('RGB')


def render(video,all_words,passages,duration,captions):
 beats=[(0,ROOT/'assets'/f'v{video}-01-{SCENES[video][0][1]}.png')]
 for passage,needle,name in SCENES[video][1:]:
  t=marker(all_words,passage,needle,last=needle in ['Gap two','Gap three','Gap four','record board approval'])
  beats.append((t,ROOT/'assets'/f'v{video}-{next(x for x in range(1,10) if (ROOT/'assets'/f'v{video}-{x:02d}-{name}.png').exists()):02d}-{name}.png'))
 manifest=[]
 # One still per caption cue prevents repeated still-image decoding during encoding.
 for j,cap in enumerate(captions):
  start=round(cap['start']*FPS)/FPS
  stop=round(cap['end']*FPS)/FPS
  if stop<=start:continue
  nframes=round((stop-start)*FPS)
  if not nframes:continue
  beat=max((b for b in beats if b[0]<=cap['start']+0.025),key=lambda b:b[0])
  image=Image.open(beat[1]).convert('RGB')
  if image.size!=(1920,1080):raise ValueError('Unexpected UI frame size')
  frame=OUT/f'frame-v{video}-{j:03d}.png'
  render_caption(image,cap['text']).save(frame)
  manifest.append({'file':frame.name,'duration':nframes/FPS,'caption':cap['text'],'ui':beat[1].name,'start':start})
 # Hold opening narration and the final UI result; no credit-roll text.
 first=manifest[0]
 if start>0:
  image=Image.open(beats[0][1]).convert('RGB')
  render_caption(image,'02 / VERSION & CONSENT — LOCAL WALKTHROUGH' if video==2 else '03 / VALIDATED ANSWERS — LOCAL WALKTHROUGH' if video==3 else '04 / BENCHMARK UNCERTAINTY — LOCAL WALKTHROUGH').save(OUT/f'frame-v{video}-opening.png')
  manifest.insert(0,{'file':f'frame-v{video}-opening.png','duration':first['start'],'caption':'Opening title','ui':beats[0][1].name})
 last=manifest[-1];tail=duration-sum(x['duration'] for x in manifest)
 if tail>0.015:
  image=Image.open(beats[-1][1]).convert('RGB')
  render_caption(image,'LOCAL READINESS GAP VERIFIED · SYNTHETIC DATA · NO LIVE CONNECTORS').save(OUT/f'frame-v{video}-ending.png')
  manifest.append({'file':f'frame-v{video}-ending.png','duration':tail,'caption':'Ending title','ui':beats[-1][1].name})
 concat=OUT/f'concat-v{video}.txt'
 with concat.open('w') as f:
  for item in manifest:f.write(f"file '{item['file']}'\nduration {item['duration']:.9f}\n")
  f.write(f"file '{manifest[-1]['file']}'\n")
 wav=make_audio(video,passages,duration)
 final=OUT/(FINAL_NAMES[video]+'.mp4')
 command=['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-vf','fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-threads','4','-c:a','aac','-b:a','128k','-ar','48000','-ac','1','-movflags','+faststart','-t',f'{duration:.6f}',str(final)]
 print('Encoding',final.name,flush=True)
 subprocess.run(command,check=True)
 result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,duration','-of','json',str(final)]))
 if not any(x.get('codec_type')=='audio' for x in result['streams']):raise ValueError('Missing audio')
 data={'video':video,'source_commit':'e3f9a9e1d10136e1e5da745959a0be58524cc366','synthetic':True,'fps':FPS,'duration':duration,'audio_passages':passages,'scene_holds':[{'start':b[0],'ui':b[1].name} for b in beats],'frames':manifest,'probe':result,'video_path':str(final),'narration_path':str(wav),'subtitles':str(OUT/(FINAL_NAMES[video]+'.srt'))}
 (OUT/(FINAL_NAMES[video]+'-manifest.json')).write_text(json.dumps(data,indent=2)+'\n')
 print('Verified',final.name,f'{duration:.2f}s',flush=True)


def main():
 results=[]
 for video in (2,3,4):
  words,passages,duration=timeline(video)
  captions=cues(words,duration)
  write_captions(captions,video)
  render(video,words,passages,duration,captions)
  results.append({'video':video,'duration':duration,'passages':passages,'captions':len(captions),'path':str(OUT/(FINAL_NAMES[video]+'.mp4'))})
 (OUT/'series-manifest.json').write_text(json.dumps({'source_commit':'e3f9a9e1d10136e1e5da745959a0be58524cc366','narration_voice':'Charon','language':'en-US','format':'1920x1080, H.264, AAC, 30 fps, burned-in English subtitles','videos':results},indent=2)+'\n')
 print('Completed three narrated lessons.',flush=True)

if __name__=='__main__':main()
