#!/usr/bin/env python3
from pathlib import Path
import json,re,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
MAN=json.loads((ROOT/'rendered/series-manifest.json').read_text())
REQUIRED={2:['VERSION & CONSENT','signing set','No version/consent conflicts'],3:['SUPPORTED','INCOMPLETE_SOURCE','NO_CLIENT_SOURCE','HUMAN REVIEWED'],4:['Cohort audit','Include outliers','$455K','P83','P70']}
checks=[]
caption_counts=[]
for entry in MAN['videos']:
 v=entry['video'];p=Path(entry['path']);sub=Path(entry['path']).with_suffix('.srt')
 manifest=json.loads((ROOT/'rendered'/f'{p.stem}-manifest.json').read_text())
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,duration','-of','json',str(p)]))
 streams=probe['streams'];video=next(s for s in streams if s['codec_type']=='video');audio=next(s for s in streams if s['codec_type']=='audio')
 def check(label,ok):checks.append({'video':v,'check':label,'pass':bool(ok)})
 check('MP4 exists and nonempty',p.exists() and p.stat().st_size>1000000)
 check('duration matches measured narration',abs(float(probe['format']['duration'])-manifest['duration'])<0.06)
 check('1920x1080 H264 at 30fps',video['codec_name']=='h264' and video['width']==1920 and video['height']==1080 and video['r_frame_rate']=='30/1')
 check('AAC narration 48kHz mono',audio['codec_name']=='aac' and audio['sample_rate']=='48000' and audio['channels']==1)
 check('video and audio durations aligned',abs(float(video['duration'])-float(audio['duration']))<0.06)
 stderr=''
 run=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','null','-'],capture_output=True,text=True)
 stderr+=run.stderr
 check('complete video and audio decode cleanly',run.returncode==0 and not stderr.strip())
 srt=sub.read_text()
 times=re.findall(r'(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})',srt)
 def seconds(t):h,m,s,ms=map(int,t);return h*3600+m*60+s+ms/1000
 valid=True;last=-1;count=0
 for m in re.finditer(r'\d+\n(\d\d:\d\d:\d\d,\d{3}) --> (\d\d:\d\d:\d\d,\d{3})\n([^\n]+(?:\n[^\n]+)?)',srt):
  # Split the SRT timestamp through the helper to keep HH:MM:SS,mmm intact.
  a=[int(x) for x in re.split('[:,]',m.group(1))];b=[int(x) for x in re.split('[:,]',m.group(2))]
  start=seconds(a);end=seconds(b);text=m.group(3);count+=1
  if start<last or end<=start or start<0 or end>manifest['duration']+0.05:valid=False
  last=start
  if len(text.split())>18 or len(text)>95 or len(text.splitlines())>3:valid=False
 check('captions are ordered and in range',valid and count>=20)
 caption_texts=re.findall(r'\n([^\n]+(?:\n[^\n]+){0,2})\n(?:\n|\Z)',srt.split('\n\n',1)[-1])
 check('caption phrases remain intact',not any(c.rstrip().endswith('durable signed') for c in caption_texts))
 caption_counts.append({'video':v,'cues':count})
 (ROOT/'rendered'/f'{p.stem}-probe.json').write_text(json.dumps(probe,indent=2)+'\n')

# Actual frames from each reading hold, with source-time values in the manifest.
samples={2:[15,45,83],3:[20,57,67,83],4:[40,64,69,82]}
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
sheet=Image.new('RGB',(1920,606*3+20),'#061019');draw=ImageDraw.Draw(sheet)
for v,times in samples.items():
 basename={2:'02-version-and-consent',3:'03-validated-answers',4:'04-benchmark-uncertainty'}[v]
 for i,t in enumerate(times):
  file=ROOT/'rendered'/f'qa-v{v}-{i+1}.png'
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(ROOT/'rendered'/(basename+'.mp4')),'-frames:v','1',str(file)],check=True)
  im=Image.open(file);assert im.size==(1920,1080)
 image=im.resize((960,540));x=(0 if i%2==0 else 960);y=20+606*(v-2);draw.text((x+8,y+8),f'LESSON {v:02} / SOURCE {t:02}:00',font=font,fill='#6adcf7');sheet.paste(image,(x,y+60))
sheet.save(ROOT/'rendered/qa-contact-sheet.png')
boolean_checks=[c for c in checks if 'pass' in c]
(ROOT/'rendered/media-verification.json').write_text(json.dumps({'checks':checks,'caption_counts':caption_counts,'passed':sum(c['pass'] for c in boolean_checks),'total':len(boolean_checks),'decoded':True,'synthetic':True,'noPublishing':True},indent=2)+'\n')
assert all(c.get('pass',True) for c in checks)
print(json.dumps({'checks':len(checks),'passed':True,'contactSheet':str(ROOT/'rendered/qa-contact-sheet.png')},indent=2),flush=True)
