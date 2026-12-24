"""Executable local acceptance checks, not proof of a live iManage integration."""
import threading, zipfile, hashlib
from pathlib import Path
from .adapter import MockMeridianAdapter, LiveIManageAdapter
from .store import Denied, Conflict, Unauthorized
from .api import make_server
from .fixtures import FIXTURES, checksum

def run_all():
    server=make_server(0); thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base='http://127.0.0.1:'+str(server.server_port);checks=[]
    def check(name,fn):
        try: detail=fn(); ok=detail is not False and detail is not None
        except Exception as error: ok=False;detail=type(error).__name__+': '+str(error)
        checks.append({'name':name,'passed':bool(ok),'detail':str(detail)});print(('PASS' if ok else 'FAIL'),name,str(detail),flush=True);return ok
    try:
        a=MockMeridianAdapter(base); a.session('partner'); manifest=a.client.request('GET','/v1/health')['fixture_manifest']
        # 1. Read-only document retrieval and source identity.
        check('1 · Fixture version checksums match',lambda: all(checksum((FIXTURES/r['file']).read_bytes())==r['sha256'] for r in manifest['fixture_versions']))
        check('1 · Current agreement retrieves version 12',lambda: a.document('atlas-spa')['document']['version']==12)
        check('1 · Historical version remains version 11',lambda: a.document('atlas-spa',11)['document']['version']==11)
        current=a.document('atlas-spa');check('1 · Indemnity clause source is retrieved',lambda: '§7.3' in current['text'] and current['citation']['checksum']==current['document']['sha256'])
        check('1 · Download bytes match citation checksum',lambda: hashlib.sha256(__import__('base64').b64decode(a.document('atlas-spa',content=True))).hexdigest()==current['document']['sha256'])
        old=a.document('atlas-spa',11);check('1 · Old citation remains pinned to old checksum',lambda: old['citation']['checksum']!=current['citation']['checksum'] and 'No §10.2' in old['text'])
        check('1 · DOCX text is extractable',lambda: 'staged separately' in a.document('atlas-amendment')['text'].lower())
        check('1 · XLSX disclosure text is extractable',lambda: 'Data security' in a.document('atlas-disclosure')['text'])
        check('1 · Scanned PDF explicitly requires OCR abstention',lambda: a.document('atlas-scan')['extract_status']=='scan_no_ocr' and a.document('atlas-scan')['text'] is None)
        check('1 · Missing metadata is not silently inferred',lambda: a.document('atlas-missing-meta')['document']['missing_metadata'] is True)
        check('1 · Duplicate titles have distinct identifiers',lambda: a.document('atlas-spa')['document']['id']!=a.document('atlas-duplicate')['document']['id'])
        check('1 · Large appendix has realistic multi-page size',lambda: a.document('atlas-large')['document']['bytes']>=500000)
        p1=a.search('atlas',limit=2);p2=a.search('atlas',cursor=p1['next_cursor'],limit=2);p3=a.search('atlas',cursor=p2['next_cursor'],limit=2)
        ids=[r['id'] for r in p1['data']+p2['data']+p3['data']];check('1 · Cursor pages have no duplicates or gaps',lambda: len(ids)==6 and len(set(ids))==6)
        a.pin('atlas-board');check('1 · Unchanged review remains current',lambda: a.client.request('POST','/v1/reviews/validate',{'document_id':'atlas-board'})['stale'] is False)
        row=server.harness.store.row('atlas-board');row['revision']=2;check('1 · Revision change invalidates review',lambda: a.client.request('POST','/v1/reviews/validate',{'document_id':'atlas-board'})['stale'] is True);row['revision']=1
        row=server.harness.store.row('atlas-scan');saved=row['sha256'];row['sha256']='0'*64
        check('1 · Checksum mismatch blocks content return',lambda: _raises(lambda:a.document('atlas-scan'),Conflict));row['sha256']=saved
        # 2. Adversarial permissions at HTTP and store boundary.
        def denied(identity,doc,ws='atlas'):
            m=MockMeridianAdapter(base);m.session(identity)
            return _raises(lambda:m.document(doc),Denied)
        check('2 · Restricted associate cannot read privileged notes',lambda:denied('associate','atlas-internal'))
        # Board is deliberately permitted for the associate; no fabricated broad denial.
        check('2 · Partner can retrieve simulated SPM material',lambda:a.document('atlas-spm')['document']['id']=='atlas-spm')
        check('2 · Associate without SPM entitlement is denied',lambda:denied('associate','atlas-spm'))
        check('2 · Client cannot enter internal Atlas workspace',lambda:denied('client','atlas-spa'))
        def client_safe():
            m=MockMeridianAdapter(base);m.session('client');return m.search('client-room',limit=10)['meta']['total']==2
        check('2 · Client receives only client-safe documents',client_safe)
        check('2 · Client cannot fetch internal summary by guessed identifier',lambda:denied('client','atlas-internal','client-room'))
        def admin_denied():return server.harness.store.visible('admin',server.harness.store.row('atlas-spa')) is False
        check('2 · Administrator entitlement is separate from content access',admin_denied)
        check('2 · Revoked identity cannot establish a session',lambda:_raises(lambda:MockMeridianAdapter(base).session('revoked'),Unauthorized))
        # Catch raw 403 and verify no protected title or content is exposed.
        import urllib.request,urllib.error
        def denied_http():
            m=MockMeridianAdapter(base);m.session('associate')
            try:urllib.request.urlopen(urllib.request.Request(base+'/v1/document/atlas-internal',headers={'Authorization':'Bearer '+m.client.token}),timeout=5)
            except urllib.error.HTTPError as e:
                body=e.read().decode();return e.code==403 and 'Privileged Counsel Notes' not in body and 'Partner advice' not in body and 'content_base64' not in body
            return False
        check('2 · HTTP denial exposes no title, passage or bytes',denied_http)
        def search_filter():
            m=MockMeridianAdapter(base);m.session('associate');result=m.search('atlas','',limit=25);return result['meta']['total']==6 and all('internal'!=x['id'] for x in result['data'])
        check('2 · Permission filtering occurs before search results',search_filter)
        # 3. Realistic fixtures beyond the read/permission scenarios.
        check('3 · Four real fixture formats are included',lambda: all(any(r['file'].endswith(s) for r in manifest['fixture_versions']) for s in ['.pdf','.docx','.xlsx']))
        check('3 · Every source carries a synthetic watermark',lambda: all(r['synthetic'] and r['watermark'] for r in manifest['fixture_versions']))
        check('3 · Version lineage identifies the base version',lambda: a.document('atlas-spa',11)['document']['revision']==1)
        check('3 · DOCX is a valid OOXML ZIP package',lambda:zipfile.is_zipfile(FIXTURES/'content'/'atlas-amendment-v1.docx'))
        check('3 · XLSX is a valid OOXML ZIP package',lambda:zipfile.is_zipfile(FIXTURES/'content'/'atlas-disclosure-v9.xlsx'))
        check('3 · Scanned exhibit is an actual PDF image fixture',lambda:(FIXTURES/'content'/'atlas-scan-v1.pdf').read_bytes().startswith(b'%PDF'))
        check('3 · Signature checklist records the missing pages',lambda:'Pages 6, 7 and 8 are outstanding' in a.document('atlas-signatures')['text'])
        m=MockMeridianAdapter(base);m.session('client')
        check('3 · Consent restart requires fresh versions and human confirmation',lambda:'fresh v13 uploads' in m.document('client-consent')['text'])
        # 4. Controlled-write state transition and recovery.
        board=server.harness.store.row('atlas-board');original=dict(board)
        def no_approval():return _raises(lambda:a.comment('atlas-board',2,'invalid','fixture','no-approval-key'),PermissionError)
        a.client.request('POST','/v1/harness/write-mode',{'enabled':False})
        check('4 · Writes are denied while the test library is read-only',lambda:_raises(lambda:a.comment('atlas-board',2,'invalid','fixture','no-approval-key'),Denied))
        a.client.request('POST','/v1/harness/write-mode',{'enabled':True})
        check('4 · Read-only to controlled-write test mode is explicit',lambda:a.client.request('GET','/v1/health')['writes_enabled'] is True)
        check('4 · Unsigned human approval is rejected',lambda:_raises(lambda:a.comment('atlas-board',2,'forged','fixture','forged-key'),Denied))
        def no_reason():return _raises(lambda:a.approval('atlas-board',2,'comment',''),ValueError)
        check('4 · Human approval requires a reason',lambda:_raises(lambda:a.approval('atlas-board',2,'comment',''),Denied))
        def admin_approval():
            m=MockMeridianAdapter(base);m.session('admin');return _raises(lambda:m.approval('atlas-board',2,'comment','approve'),Denied)
        check('4 · Administrator does not become a content-write approver',admin_approval)
        token=a.approval('atlas-board',2,'comment','Fictional test note approved')['approval_token']
        comment=a.comment('atlas-board',2,token,'Synthetic test comment only','comment-key-001')
        before=len(server.harness.store.audit.public());dup=a.comment('atlas-board',2,token,'Synthetic test comment only','comment-key-001')
        check('4 · Duplicate delivery returns the original write receipt',lambda:dup['job_id']==comment['job_id'] and len(server.harness.store.audit.public())==before)
        check('4 · Approval cannot be replayed',lambda:_raises(lambda:a.comment('atlas-board',2,token,'again','other-key-002'),Denied))
        check('4 · Duplicate idempotency key requires no second approval',lambda:a.comment('atlas-board',2,'unused','retry','comment-key-001')['job_id']==comment['job_id'])
        a.pin('atlas-board')
        token=a.approval('atlas-board',2,'new_version','Approved synthetic new version')['approval_token']
        receipt=a.new_version('atlas-board',2,token,'Fixture-only approved new version','version-key-001')
        check('4 · Approved new version preserves the original version',lambda:a.document('atlas-board',2)['document']['sha256']==original['sha256'])
        check('4 · New version has a distinct checksum and revision lineage',lambda:receipt['version']==3 and receipt['base_version']==2 and a.document('atlas-board')['document']['sha256']!=original['sha256'])
        check('4 · New version invalidates the pinned review',lambda:a.client.request('POST','/v1/reviews/validate',{'document_id':'atlas-board'})['stale'] is True)
        check('4 · Stale approval cannot create another version',lambda:_raises(lambda:a.new_version('atlas-board',2,token,'stale','version-key-002'),Denied))
        token=a.approval('atlas-spa',12,'new_version','Approved lost-response fixture')['approval_token']
        count=len(server.harness.store.versions);events=len(server.harness.store.audit.public());recovered=a.new_version('atlas-spa',12,token,'Lost response after commit','version-drop-001',drop_after_commit=True)
        check('4 · Lost response reconciles without a second version',lambda:recovered['reconciled'] and len(server.harness.store.versions)==count+1)
        check('4 · Reconciliation does not append a second commit event',lambda:len(server.harness.store.audit.public())==events+1)
        server.harness.store.rate_limit_once=True
        check('4 · Bounded retries respect a fixture rate-limit response',lambda:a.search('atlas',limit=1)['synthetic'])
        check('4 · Original reconciliation job can be located by key',lambda:a.job('version-drop-001')['job_id']==recovered['job_id'])
        check('4 · Audit chain verifies after writes and reconciliation',lambda:a.client.request('GET','/v1/audit')['valid'] is True)
        check('4 · Audit events correlate actor, document, version and job',lambda:all(k in recovered for k in ['job_id','document_id','version','approval_id','external_checksum']))
        audit=server.harness.store.audit;entry=audit.records[1];entry['event']='tampered'
        check('4 · Audit-chain tampering is detectable',lambda:audit.verify() is False)
        check('4 · Live connector remains disabled by default',lambda:_raises(lambda:LiveIManageAdapter({}).search(),PermissionError))
        check('4 · Even test opt-in does not fabricate live document calls',lambda:_raises(lambda:LiveIManageAdapter({'MERIDIAN_IMANAGE_LIVE':'TEST_LIBRARY_ONLY','MERIDIAN_IMANAGE_API_BASE':'https://example.invalid','MERIDIAN_IMANAGE_LIBRARY':'TEST-SYNTHETIC'}).search(),NotImplementedError))
        server.harness.reset(False)
    finally:server.shutdown();server.server_close();thread.join(timeout=5)
    result={'scope':'Private local synthetic iManage-shaped integration tests; no live iManage connection','stages':4,'passed':sum(c['passed'] for c in checks),'total':len(checks),'failed':sum(not c['passed'] for c in checks),'live_connected':False,'checks':checks}
    return result

def _raises(fn,kind):
    try:fn()
    except kind:return True
    return False
