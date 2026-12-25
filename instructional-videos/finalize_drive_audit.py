#!/usr/bin/env python3
"""Verify the finalized Drive delivery inventory; no Drive mutations."""
from pathlib import Path
import json,hashlib,datetime
R=Path(__file__).resolve().parent
keys={'Videos':'videos','Captions':'captions','Guides':'guides','QA':'qa','Production Sources':'sources'}
folders={n:json.loads((R/f'drive-{k}-folder.json').read_text()) for n,k in keys.items()}
old=json.loads((R/'drive-upload-inventory.json').read_text())
expected={e['name']:e for e in old}
for name,path,folder in [('FINAL_STATUS.md',R/'drive-FINAL_STATUS.md','ROOT'),('final-drive-verification.json',R/'drive-final-audit.json','QA')]:
 expected[name]={'name':name,'bytes':path.stat().st_size,'md5':hashlib.md5(path.read_bytes()).hexdigest(),'folder':folder}
remote={}
for k in keys.values():
 for f in json.loads((R/f'drive-current-{k}.json').read_text())['files']:remote[f['name']]=f
for filename in ('drive-final-root-verified.json','drive-final-qa-verified.json'):
 for f in json.loads((R/filename).read_text())['files']:remote[f['name']]=f
remote={n:f for n,f in remote.items() if f['mimeType']!='application/vnd.google-apps.folder'}
assert len(remote)==len(expected)==20,(len(remote),len(expected))
root_id=json.loads((R/'drive-root-folder.json').read_text())['id']
for e in expected.values():
 f=remote[e['name']]
 assert int(f['size'])==e['bytes'],e['name']
 assert f['md5Checksum']==e['md5'],e['name']
 assert f['parents']==[root_id if e['folder']=='ROOT' else folders[e['folder']]['id']],e['name']
root=json.loads((R/'drive-final-root-verified.json').read_text())['files']
assert {f['name'] for f in root if f['mimeType']=='application/vnd.google-apps.folder'}==set(keys)
for k in keys.values():
 permissions=json.loads((R/f'drive-final-permissions-{k}.json').read_text())['permissions']
 assert len(permissions)==1 and permissions[0]['role']=='owner' and permissions[0]['type']=='user'
permissions=json.loads((R/'drive-final-permissions-root.json').read_text())['permissions']
assert len(permissions)==1 and permissions[0]['role']=='owner' and permissions[0]['type']=='user'
result={'verified':True,'finalized_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'total_drive_files':20,'existing_content_files':18,'subfolders':5,'new_index_and_audit':2,'all_sizes_md5_parent_ids_match':True,'folder_owner_only_recheck':True,'root_folder_url':json.loads((R/'drive-root-folder.json').read_text())['webViewLink'],'index':remote['FINAL_STATUS.md'],'audit':remote['final-drive-verification.json'],'videos':[{k:f[k] for k in ('name','id','size','md5Checksum','webViewLink')} for n,f in remote.items() if n.endswith('.mp4')],'published':False,'app_source_changed':False,'team_editor_access':'Outstanding; team Google emails or group address required.'}
(R/'drive-final-delivery-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('verified','total_drive_files','existing_content_files','subfolders','new_index_and_audit','all_sizes_md5_parent_ids_match','folder_url' if False else 'root_folder_url','published','app_source_changed','team_editor_access')},indent=2))
