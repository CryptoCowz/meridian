#!/usr/bin/env python3
"""Build a flat static-website ZIP: reviewed app + media library + all supporting files."""
from pathlib import Path
import zipfile,json,hashlib,datetime
R=Path(__file__).resolve().parent
DELIVERY=Path('/home/ubuntu/meridian-delivery')
OUTPUT=R/'meridian-website-complete.zip'
app_manifest=json.loads((DELIVERY/'package-manifest.json').read_text())
files={}
def digest(b):return hashlib.sha256(b).hexdigest()
app_zip=R.parent/'meridian-prototype.zip'
expected_hash=digest(app_zip.read_bytes())
with zipfile.ZipFile(app_zip) as z:
 assert z.testzip() is None
 for info in z.infolist():
  if info.is_dir():continue
  data=z.read(info.filename)
  assert info.filename not in files,info.filename
  files[info.filename]=data
assert len(files)==app_manifest['browser_file_count']==39
identity=digest('\n'.join(digest(data) for _,data in sorted(files.items())).encode())
assert identity==app_manifest['file_byte_identity_sha256'],'Reviewed responsive web-export bytes changed'

media_zip=R/'meridian-instructional-videos-complete.zip'
media_sha256=digest(media_zip.read_bytes())
media_count=0
with zipfile.ZipFile(media_zip) as z:
 assert z.testzip() is None
 for info in z.infolist():
  if info.is_dir():continue
  name='instructional-videos/'+info.filename.split('/',1)[1]
  assert '..' not in Path(name).parts
  assert name not in files,name
  files[name]=z.read(info.filename);media_count+=1
assert media_count==20
files['instructional-videos/index.html']=(R/'web-library.html').read_bytes()
files['instructional-videos/meridian-instructional-videos-complete.zip']=media_zip.read_bytes()
source_zip=R/'rendered/series-manifest.json'
series=json.loads(source_zip.read_text())
assert len(series['videos'])==3
source_files={'docs/DEPLOYMENT.md':DELIVERY/'DEPLOYMENT.md','docs/NAVIGATION_INSTRUCTION_BOOKLET.md':DELIVERY/'NAVIGATION_INSTRUCTION_BOOKLET.md','docs/meridian-web-deployment-manifest.json':DELIVERY/'package-manifest.json','SERVER_SETUP.md':R/'SERVER_SETUP.md'}
for name,p in source_files.items():files[name]=p.read_bytes()
for name,data in files.items():
 assert not name.startswith('/') and '..' not in Path(name).parts
 assert isinstance(data,bytes) and data,name

def save_zip():
 with zipfile.ZipFile(OUTPUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,data in sorted(files.items()):
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
   info.compress_type=zipfile.ZIP_DEFLATED
   info.external_attr=(0o100644<<16)
   z.writestr(info,data)
save_zip()
release={
 'format_version':'1.0',
 'packaged_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source_commit':app_manifest['source_commit'],
 'website_root':'Extract archive contents directly into public website root; no outer site/ folder.',
 'synthetic':True,'published':False,'app_source_changed':False,
 'web_export':{'files':39,'archive_sha256':expected_hash,'ordered_file_identity_sha256':identity,'bytes_preserved':True,'responsive_mode':True,'responsive_checks':93,'desktop_navigation_checks':244},
 'media':{'delivery_files':20,'complete_zip_sha256':media_sha256,'library_page':'instructional-videos/index.html','source_archive_entries':127},
 'counts_before_manifest':{'files':len(files),'bytes':sum(map(len,files.values()))}
}
files['release-manifest.json']=(json.dumps(release,indent=2)+'\n').encode()
save_zip()
zip_hash=digest(OUTPUT.read_bytes())
checksum=OUTPUT.with_suffix('.sha256')
checksum.write_text(zip_hash+'  '+OUTPUT.name+'\n')
with zipfile.ZipFile(OUTPUT) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(files)==66
 for name,data in files.items():assert z.read(name)==data,name
print(json.dumps({'path':str(OUTPUT),'bytes':OUTPUT.stat().st_size,'files':len(files),'archive_sha256':zip_hash,'checksum_path':str(checksum),'web_export_bytes_verified':True,'media_crc_and_bytes_verified':True},indent=2))
