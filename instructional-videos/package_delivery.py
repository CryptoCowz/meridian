#!/usr/bin/env python3
"""Package verified instructional-video deliverables and reusable sources; never publish."""
from pathlib import Path
import hashlib,json,shutil,zipfile

ROOT=Path(__file__).resolve().parent
DELIVERY=Path('/home/ubuntu/meridian-delivery')
VIDEOS=DELIVERY/'instructional-videos'
VIDEOS.mkdir(parents=True,exist_ok=True)
verification=json.loads((ROOT/'rendered/media-verification.json').read_text())
assert verification['passed']==verification['total'],verification

# Stable absolute-path filenames have no spaces, so the guide's inline links stay portable.
copy_names=['README.md','VIEWING_GUIDE.md','storyboard.md']
for src in [ROOT/'README.md',ROOT/'VIEWING_GUIDE.md',ROOT/'storyboard.md']:
    text=src.read_text()
    text=text.replace('meridian-instructional-video-sources.zip','/home/ubuntu/meridian-delivery/meridian-instructional-video-sources.zip')
    text=text.replace('rendered/02-version-and-consent','02-version-and-consent')
    text=text.replace('rendered/03-validated-answers','03-validated-answers')
    text=text.replace('rendered/04-benchmark-uncertainty','04-benchmark-uncertainty')
    (VIDEOS/src.name).write_text(text)

copy_names += ['storyboard-contact-sheet.png','qa-contact-sheet.png','media-verification.json']
shutil.copy2(ROOT/'storyboard-contact-sheet.png',VIDEOS/'storyboard-contact-sheet.png')
shutil.copy2(ROOT/'rendered/qa-contact-sheet.png',VIDEOS/'qa-contact-sheet.png')
shutil.copy2(ROOT/'rendered/media-verification.json',VIDEOS/'media-verification.json')
for entry in verification.get('videos',[]):
    pass
for series in json.loads((ROOT/'rendered/series-manifest.json').read_text())['videos']:
    path=Path(series['path'])
    for ext in ('.mp4','.srt','.vtt'):
        shutil.copy2(path.with_suffix(ext),VIDEOS/path.with_suffix(ext).name)
        copy_names.append(path.with_suffix(ext).name)

zip_path=DELIVERY/'meridian-instructional-video-sources.zip'
source_files=[
    'README.md','VIEWING_GUIDE.md','storyboard.md','storyboard-contact-sheet.png','states.json',
    'capture.css','capture_states.py','render_series.py','verify_series.py','package_delivery.py',
    'rendered/series-manifest.json','rendered/media-verification.json','rendered/qa-contact-sheet.png',
    'rendered/playback-analysis.md','rendered/02-version-and-consent-playback-review.txt',
    'rendered/02-version-and-consent-audio-check.log','rendered/final-playback-review.txt'
]
source_files += [str(p.relative_to(ROOT)) for folder in ('assets','audio','captions') for p in sorted((ROOT/folder).rglob('*')) if p.is_file()]
for series in json.loads((ROOT/'rendered/series-manifest.json').read_text())['videos']:
    path=Path(series['path'])
    source_files.extend(['rendered/'+path.stem+suffix for suffix in ('.mp4','.srt','.vtt','-narration.wav','-manifest.json','-probe.json')])
source_files=sorted(set(source_files))
with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name in source_files:
        p=ROOT/name
        assert p.is_file(),name
        z.write(p,'meridian-instructional-video-sources/'+name)

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None,'ZIP CRC error'
    names=set(z.namelist())
    for name in source_files:
        assert 'meridian-instructional-video-sources/'+name in names
    assert not any('/frame-' in n or n.endswith('.pyc') or '/__pycache__/' in n for n in names)
    for series in json.loads((ROOT/'rendered/series-manifest.json').read_text())['videos']:
        p=Path(series['path'])
        assert hashlib.sha256(z.read('meridian-instructional-video-sources/rendered/'+p.name)).hexdigest()==digest(p)

files=[]
for name in sorted(copy_names):
    p=VIDEOS/name
    files.append({'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)})
manifest={'source_commit':'e3f9a9e1d10136e1e5da745959a0be58524cc366','synthetic':True,'published':False,'verification':{'passed':verification['passed'],'total':verification['total']},'files':files,'source_package':{'path':str(zip_path),'bytes':zip_path.stat().st_size,'sha256':digest(zip_path),'files':len(source_files),'crc_verified':True}}
(VIDEOS/'delivery-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(VIDEOS/'SHA256SUMS').write_text(''.join(h['sha256']+'  '+Path(h['path']).name+'\n' for h in files)+manifest['source_package']['sha256']+'  '+zip_path.name+'\n')
print(json.dumps({'verified_checks':verification['passed'],'delivery_files':len(files),'source_files':len(source_files),'source_zip_bytes':zip_path.stat().st_size,'source_zip_sha256':manifest['source_package']['sha256']},indent=2),flush=True)
