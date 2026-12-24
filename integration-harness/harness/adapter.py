"""Normalized adapter over the synthetic API; live iManage writes are intentionally absent."""
import json, os, time, urllib.parse, urllib.request, urllib.error
from .store import Denied, Missing, Unauthorized, Conflict, UnknownOutcome


class TransportError(Exception):
    pass


class Client:
    def __init__(self, base, token=None, sleeper=time.sleep):
        self.base = base.rstrip('/'); self.token = token; self.sleeper = sleeper
    def request(self, method, path, data=None):
        headers = {'Content-Type': 'application/json'}
        if self.token: headers['Authorization'] = 'Bearer ' + self.token
        payload = json.dumps(data).encode() if data is not None else None
        for attempt in range(3):
            try:
                request = urllib.request.Request(self.base + path, payload, headers, method=method)
                with urllib.request.urlopen(request, timeout=8) as response:
                    return json.loads(response.read())
            except urllib.error.HTTPError as error:
                body = json.loads(error.read() or b'{}')
                if error.code == 429 and attempt < 2:
                    self.sleeper(float(error.headers.get('Retry-After', '.02'))); continue
                if body.get('error') == 'OUTCOME_UNKNOWN': raise UnknownOutcome(body.get('job_id'))
                exception = {401: Unauthorized, 403: Denied, 404: Missing, 409: Conflict}.get(error.code, TransportError)
                exc = exception(body.get('message', 'API request failed')); exc.status = error.code; raise exc
            except (urllib.error.URLError, TimeoutError):
                if attempt < 2: self.sleeper(.02*(attempt+1)); continue
                raise TransportError('Fixture transport unavailable')
        raise TransportError('Bounded retries exhausted')


class MockMeridianAdapter:
    """The mock server, not this adapter, enforces access and write gates."""
    def __init__(self, base):
        self.base = base
    def session(self, identity):
        self.client = Client(self.base); response = self.client.request('POST', '/v1/session', {'identity': identity})
        self.client.token = response['access_token']; return response
    def search(self, workspace, query='', cursor=None, limit=3):
        path = '/v1/search?' + urllib.parse.urlencode({k:v for k,v in {'workspace':workspace,'query':query,'cursor':cursor,'limit':limit}.items() if v is not None})
        return self.client.request('GET', path)
    def document(self, document_id, version=None, content=False):
        path = '/v1/' + ('content/' if content else 'document/') + document_id
        if version is not None: path += '?version='+str(version)
        return self.client.request('GET', path)
    def pin(self, document_id):
        return self.client.request('POST', '/v1/reviews/pin', {'document_id':document_id})
    def approval(self, document_id, version, action, reason):
        return self.client.request('POST', '/v1/approval', {'document_id':document_id,'version':version,'action':action,'reason':reason})
    def comment(self, document_id, version, approval_token, comment, key):
        return self.client.request('POST', '/v1/comment', {'document_id':document_id,'version':version,'approval_token':approval_token,'comment':comment,'idempotency_key':key})
    def new_version(self, document_id, base_version, approval_token, note, key, drop_after_commit=False):
        data={'document_id':document_id,'base_version':base_version,'approval_token':approval_token,'note':note,'idempotency_key':key,'drop_after_commit':drop_after_commit}
        try:
            return self.client.request('POST', '/v1/version', data)
        except UnknownOutcome:
            receipt=self.client.request('GET','/v1/jobs/'+urllib.parse.quote(key))
            assert receipt['idempotency_key']==key
            return dict(receipt, reconciled=True)
    def job(self,key): return self.client.request('GET','/v1/jobs/'+urllib.parse.quote(key))


class LiveIManageAdapter:
    """Deliberately guarded research boundary, not an implemented live connector."""
    def __init__(self, environ=None):
        env = environ if environ is not None else os.environ
        self.enabled = env.get('MERIDIAN_IMANAGE_LIVE') == 'TEST_LIBRARY_ONLY'
        self.host = env.get('MERIDIAN_IMANAGE_API_BASE', '')
        self.library = env.get('MERIDIAN_IMANAGE_LIBRARY', '')
        if not self.host.startswith('https://') or not self.library.startswith('TEST-'):
            self.enabled = False
    def require_read_boundary(self):
        if not self.enabled:
            raise PermissionError('Live iManage connection is disabled; approved test library and separate adapter review are required')
        raise NotImplementedError('Map and validate the current tenant-specific iManage API contract before enabling live requests')
    def search(self, *args, **kwargs): self.require_read_boundary()
    def document(self, *args, **kwargs): self.require_read_boundary()
    def comment(self, *args, **kwargs): raise PermissionError('Live iManage writes are not implemented by this private harness')
    def new_version(self, *args, **kwargs): raise PermissionError('Live iManage writes are not implemented by this private harness')
