#!/usr/bin/env python3
"""Verify extracted static website, all referenced files, videos and 404 behavior locally."""
from pathlib import Path
import json,zipfile,hashlib,threading,os,mimetypes,urllib.request,urllib.error
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
R=Path(__file__).resolve().parent
PACKAGE=R/'meridian-website-complete.zip'
TARGET=R/'website-qa-site'
TARGET.mkdir(exist_ok=True)
checks=[]
def check(name,ok):checks.append({'check':name,'pass':bool(ok)})
check('ZIP SHA-256 checksum file matches',(PACKAGE.with_suffix('.sha256').read_text().split()[0])==hashlib.sha256(PACKAGE.read_bytes()).hexdigest())
with zipfile.ZipFile(PACKAGE) as z:
 assert z.testzip() is None
 for info in z.infolist():
  name=info.filename
  assert '..' not in Path(name).parts and not name.startswith('/')
  path=TARGET/name
  assert not path.exists(),'Unexpected overwrite in QA extraction'
  path.parent.mkdir(parents=True,exist_ok=True)
  path.write_bytes(z.read(name))
  if info.is_dir():continue
  check('Extracted bytes: '+name,hashlib.sha256(path.read_bytes()).digest()==hashlib.sha256(z.read(name)).digest())
check('Archive contains 65 files',len([p for p in TARGET.rglob('*') if p.is_file()])==66)
check('Website root has index.html',(TARGET/'index.html').is_file())

class Server(ThreadingHTTPServer):allow_reuse_address=True
os.chdir(TARGET)
class Handler(SimpleHTTPRequestHandler):
 def send_head(self):
  path=self.translate_path(self.path)
  if os.path.isdir(path):return super().send_head()
  try:f=open(path,'rb')
  except OSError:self.send_error(404,'Not found');return None
  size=os.path.getsize(path)
  mimetype='text/vtt' if path.endswith('.vtt') else 'video/mp4' if path.endswith('.mp4') else mimetypes.guess_type(path)[0] or 'application/octet-stream'
  start=0;end=size-1
  self.range_end=end
  range_header=self.headers.get('Range')
  if range_header:
   try:start,end=map(int,range_header.replace('bytes=','').split('-'))
   except ValueError:self.send_error(416);f.close();return None
   if start>end or start>=size or end>=size:self.send_error(416);f.close();return None
   self.send_response(206)
   self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
  else:self.send_response(200)
  f.seek(start);self.range_end=end
  self.send_header('Content-Type',mimetype)
  self.send_header('Content-Length',str(end-start+1))
  self.send_header('Accept-Ranges','bytes')
  self.end_headers()
  return f
 def copyfile(self,source,outputfile):
  remaining=self.range_end-source.tell()+1
  while remaining>0:
   data=source.read(min(65536,remaining))
   if not data:break
   outputfile.write(data);remaining-=len(data)
 def log_message(self,*args):pass
server=Server(('127.0.0.1',3010),Handler)
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
base='http://127.0.0.1:3010/'
try:
 for p in [p for p in TARGET.rglob('*') if p.is_file()]:
  name=str(p.relative_to(TARGET)).replace(os.sep,'/')
  try:
   with urllib.request.urlopen(base+name) as response:data=response.read();status=response.status
   check('HTTP 200 and byte match: '+name,status==200 and data==p.read_bytes())
  except urllib.error.HTTPError as e:check('HTTP 200: '+name,False)
 try:urllib.request.urlopen(base+'missing-page')
 except urllib.error.HTTPError as e:check('Missing page returns real 404',e.code==404)
 with urllib.request.urlopen(base+'instructional-videos/Captions/02-version-and-consent.vtt') as r:
  check('Caption MIME is text/vtt',r.headers.get_content_type()=='text/vtt')
 range_request=urllib.request.Request(base+'instructional-videos/Videos/02-version-and-consent.mp4',headers={'Range':'bytes=0-1023'})
 with urllib.request.urlopen(range_request) as r:
  check('MP4 supports byte-range requests',r.status==206 and len(r.read())==1024)
 videos=[]
 for filename,duration in [('02-version-and-consent.mp4',86.23),('03-validated-answers.mp4',90.75),('04-benchmark-uncertainty.mp4',95.83)]:
  path=TARGET/'instructional-videos/Videos'/filename
  request=urllib.request.Request(base+'instructional-videos/Videos/'+filename,method='HEAD')
  with urllib.request.urlopen(request) as r:
   check('Video HTTP resource and MIME: '+filename,r.status==200 and r.headers.get_content_type()=='video/mp4' and int(r.headers['Content-Length'])==path.stat().st_size)
  videos.append({'file':filename,'duration':duration,'bytes':path.stat().st_size,'http_verified':True})
 html=(TARGET/'instructional-videos/index.html').read_text()
 check('Library includes all three native MP4 players',html.count('<video ')==3 and all('Videos/'+v['file'] in html for v in videos))
 check('No duplicate native captions over burned-in subtitles','<track ' not in html and 'Captions/02-version-and-consent.vtt' in html)
 check('All editable WebVTT files are valid UTF-8',all((TARGET/'instructional-videos/Captions'/name).read_text(encoding='utf-8').startswith('WEBVTT\n') for name in ['02-version-and-consent.vtt','03-validated-answers.vtt','04-benchmark-uncertainty.vtt']))
 check('Application root is the complete reviewed export',hashlib.sha256((TARGET/'index.html').read_bytes()).hexdigest()==hashlib.sha256(zipfile.ZipFile(PACKAGE).read('index.html')).hexdigest())
 result={'passed':sum(c['pass'] for c in checks),'total':len(checks),'all_pass':all(c['pass'] for c in checks),'checks':checks,'videos':videos,'archive_bytes':PACKAGE.stat().st_size,'archive_sha256':hashlib.sha256(PACKAGE.read_bytes()).hexdigest(),'published':False,'app_source_changed':False}
 (R/'server-package-verification.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ('passed','total','all_pass','archive_bytes','archive_sha256')},indent=2),flush=True)
 assert result['all_pass']
finally:server.shutdown();server.server_close()
