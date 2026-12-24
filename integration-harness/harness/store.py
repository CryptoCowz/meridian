"""Permission-aware, synthetic DMS state. No filesystem client data is accepted."""
import base64, copy, hashlib, json, shutil, subprocess, time, uuid, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from .auth import USERS
from .audit import AuditLedger
from .fixtures import FIXTURES, WATERMARK, checksum, make_pdf

class Denied(Exception):
    status = 403
    code = 'ACCESS_DENIED'
class Missing(Exception):
    status = 404
    code = 'NOT_FOUND'
class Unauthorized(Exception):
    status = 401
    code = 'SESSION_REQUIRED'
class Conflict(Exception):
    status = 409
    code = 'VERSION_OR_JOB_CONFLICT'
class UnknownOutcome(Exception):
    def __init__(self, job_id): super().__init__('Commit may have succeeded; reconcile before retrying'); self.job_id = job_id


def extract(data, fmt):
    if fmt == 'application/pdf':
        p = subprocess.run(['pdftotext', '-layout', '-', '-'], input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)
        return p.stdout.decode('utf-8', errors='replace').strip() or None
    if fmt.startswith('application/vnd.openxmlformats-officedocument'):
        with zipfile.ZipFile(__import__('io').BytesIO(data)) as z:
            target = 'word/document.xml' if 'wordprocessing' in fmt else 'xl/worksheets/sheet1.xml'
            root = ET.fromstring(z.read(target)); text = '\n'.join(t.strip() for t in root.itertext() if t.strip())
            return text or None
    return data.decode('utf-8', errors='replace')


class Store:
    def __init__(self, manifest_path=None, allow_writes=False, clock=time.time, sessions=None):
        manifest = json.loads(Path(manifest_path or FIXTURES/'manifest.json').read_text())
        self.versions = {(r['id'], r['version']): dict(r, comments=[], text=None, checked_out_by=None, dirty=False) for r in manifest['fixture_versions']}
        self.latest = {}
        for fixture in manifest['fixture_versions']:
            self.latest[fixture['id']] = max(self.latest.get(fixture['id'], 0), fixture['version'])
        self.fixture_manifest = manifest
        self.allow_writes = allow_writes
        self.clock = clock
        self.audit = AuditLedger()
        self.jobs = {}
        self.jobs_owner = {}
        for directory in (FIXTURES/'content').iterdir():
            if directory.is_dir():
                import shutil
                shutil.rmtree(directory)
        self.review_pins = {}
        self.sessions = sessions
    def actor(self, identity):
        if identity not in USERS or USERS[identity]['revoked']:
            raise Unauthorized()
        return USERS[identity]
    def authorize_workspace(self, identity, workspace):
        user = self.actor(identity)
        if not user['content_access'] or workspace not in user['workspaces']:
            raise Denied()
    def row(self, document_id, version=None):
        if document_id not in self.latest: raise Missing()
        row = self.versions[(document_id, version if version is not None else self.latest[document_id])]
        if row is None: raise Missing()
        return row
    def authorize_document(self, identity, row):
        self.authorize_workspace(identity, row['workspace'])
        user = self.actor(identity)
        if row.get('privileged') and not user['allow_privileged']: raise Denied()
        if row.get('restricted') and user['role'] not in ['partner']: raise Denied()
        if row.get('spm_required') and user['spm_enforced'] is not True: raise Denied()
        if row['workspace'] == 'client-room' and not row.get('client_safe'): raise Denied()
    def metadata(self, row):
        keys = ['id', 'workspace', 'title', 'version', 'revision', 'content_type', 'bytes', 'sha256', 'bytes', 'privileged', 'restricted', 'spm_required', 'synthetic', 'watermark', 'client_safe', 'missing_metadata']
        return {k: row.get(k) for k in keys}
    def visible(self, identity, row):
        try: self.authorize_document(identity, row); return True
        except Denied: return False
    def search(self, identity, workspace, query='', cursor=None, limit=3):
        self.authorize_workspace(identity, workspace); limit = max(1, min(int(limit), 25)); offset = int(base64.urlsafe_b64decode(cursor).decode()) if cursor else 0
        rows = []
        for doc_id, version in sorted(self.latest.items()):
            row = self.versions[(doc_id, version)]
            if row['workspace'] != workspace or not self.visible(identity, row): continue
            text = self.text(row)
            if query.lower() not in (row['title'] + ' ' + (text or '')).lower(): continue
            rows.append(self.metadata(row))
        next_cursor = base64.urlsafe_b64encode(str(offset+limit).encode()).decode() if offset+limit < len(rows) else None
        return {'data': rows[offset:offset+limit], 'meta': {'total': len(rows), 'permission_filtered': True, 'fixture_pages': True}, 'next_cursor': next_cursor, 'synthetic': True}
    def text(self, row):
        if row.get('text') is None:
            if row.get('extract_status') == 'scan_no_ocr': return None
            row['text'] = extract((FIXTURES/row['file']).read_bytes(), row['content_type'])
        return row['text']
    def retrieve(self, identity, document_id, version=None, record_read=True):
        row = self.row(document_id, version); self.authorize_document(identity, row)
        data = (FIXTURES/row['file']).read_bytes()
        if checksum(data) != row['sha256']:
            self.audit.append('integrity_failure', actor=identity, document_id=document_id, version=row['version'])
            raise Conflict()
        text = self.text(row)
        if record_read: self.audit.append('document_read', actor=identity, document_id=document_id, version=row['version'], source_checksum=row['sha256'])
        return {'document': self.metadata(row), 'text': text, 'extract_status': row.get('extract_status', 'complete' if text else 'empty'), 'citation': {'source_id': document_id, 'library': 'synthetic-test-library', 'version': row['version'], 'revision': row['revision'], 'checksum': row['sha256'], 'title': row['title']}, 'content_base64': base64.b64encode(data).decode()}
    def pin_review(self, identity, document_id):
        doc = self.retrieve(identity, document_id)['document']; key = identity+':'+document_id
        self.review_pins[key] = {'version': doc['version'], 'revision': doc['revision'], 'checksum': doc['sha256']}; return self.review_pins[key]
    def review_is_stale(self, identity, document_id):
        pin = self.review_pins.get(identity+':'+document_id)
        if not pin: return False
        row = self.row(document_id); return pin['version'] != row['version'] or pin['revision'] != row['revision'] or pin['checksum'] != row['sha256']
    def _write_gate(self, identity, row, version, action, approval_token):
        self.authorize_document(identity, row)
        if not self.allow_writes:
            self.audit.append('write_denied', actor=identity, document_id=row['id'], action=action)
            raise Denied()
        if row['version'] != version or row.get('dirty'): raise Conflict()
        if self.sessions is None: raise Denied()
        return self.sessions.consume_approval(identity, approval_token, row['id'], version, action)
    def add_comment(self, identity, document_id, version, approval_token, comment, idempotency_key):
        if not idempotency_key or len(idempotency_key) < 8: raise Conflict()
        if idempotency_key in self.jobs:
            if self.jobs_owner[idempotency_key] != identity or self.jobs[idempotency_key]['document_id'] != document_id: raise Conflict()
            return self.jobs[idempotency_key]
        row = self.row(document_id, version); approval = self._write_gate(identity, row, version, 'comment', approval_token)
        data=(FIXTURES/row['file']).read_bytes()
        if checksum(data) != row['sha256']: raise Conflict()
        receipt = {'job_id': uuid.uuid4().hex, 'idempotency_key': idempotency_key, 'document_id': document_id, 'version': version, 'action': 'comment', 'approval_id': approval['approval_id'], 'status': 'committed', 'external_checksum': checksum(json.dumps(comment).encode()), 'synthetic': True}
        row['comments'].append({'actor': identity, 'text': comment, 'approval_id': approval['approval_id'], 'job_id': receipt['job_id']}); self.jobs[idempotency_key] = receipt
        self.jobs_owner[idempotency_key]=identity
        self.audit.append('comment_committed', **receipt); return receipt
    def create_version(self, identity, document_id, base_version, approval_token, note, idempotency_key, drop_after_commit=False):
        if not idempotency_key or len(idempotency_key) < 8: raise Conflict()
        if idempotency_key in self.jobs:
            if self.jobs_owner[idempotency_key] != identity or self.jobs[idempotency_key]['document_id'] != document_id: raise Conflict()
            return self.jobs[idempotency_key]
        row = self.row(document_id, base_version); approval = self._write_gate(identity, row, base_version, 'new_version', approval_token)
        if checksum((FIXTURES/row['file']).read_bytes()) != row['sha256']: raise Conflict()
        if row['checked_out_by'] not in [None, identity]: raise Conflict()
        temp = FIXTURES/'content'/(document_id+'-'+idempotency_key+'.pdf')
        make_pdf(temp, 'SYNTHETIC APPROVED TEST VERSION\n'+WATERMARK+'\nBased on version '+str(base_version)+'\nHuman approval: '+approval['approval_id']+'\nNote: '+note+'\nNo real agreement is amended by this fixture.')
        new_version = max(v for d,v in self.versions if d==document_id)+1; data=temp.read_bytes(); temp.unlink()
        new = dict(row, version=new_version, revision=1, bytes=len(data), sha256=checksum(data), file=str(Path('content')/document_id/str(new_version)/'version.pdf'), comments=[], checked_out_by=None, dirty=False, text=None)
        destination=FIXTURES/new['file']; destination.parent.mkdir(parents=True,exist_ok=True); destination.write_bytes(data)
        row['checked_out_by']=None; row['dirty']=False
        receipt={'job_id':uuid.uuid4().hex,'idempotency_key':idempotency_key,'document_id':document_id,'version':new_version,'base_version':base_version,'action':'new_version','approval_id':approval['approval_id'],'status':'committed','external_checksum':new['sha256'],'synthetic':True}
        self.jobs[idempotency_key]=receipt; self.jobs_owner[idempotency_key]=identity
        # Commit before any simulated lost response; a new version never overwrites the base document.
        self.versions[(document_id,new_version)]=new; self.latest[document_id]=new_version
        self.audit.append('version_committed', **receipt)
        if drop_after_commit: raise UnknownOutcome(receipt['job_id'])
        return receipt
    def job(self, identity, key):
        self.actor(identity)
        if self.jobs_owner.get(key) != identity: raise Missing()
        return self.jobs[key]
    def public_state(self):
        return {'synthetic':True,'live_connected':False,'documents':len(self.latest),'versions':len(self.versions),'writes_enabled':self.allow_writes,'audit_chain_valid':self.audit.verify(),'identities':[{k:v for k,v in USERS[n].items() if k not in ['workspaces']}|{'workspaces':USERS[n]['workspaces'],'identity':n} for n in USERS],'audit_events':self.audit.public(),'comments':sum(len(r['comments']) for d,r in self.versions.items() if d[1]==self.latest[d[0]]),'fixture_manifest':self.fixture_manifest}
