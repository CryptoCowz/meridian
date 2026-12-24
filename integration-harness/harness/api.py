"""Private synthetic API. Loopback only; no real iManage transport."""
import json, threading, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from .auth import SessionDirectory
from .store import Store, Denied, Missing, Unauthorized, Conflict, UnknownOutcome

WEB = __import__('pathlib').Path(__file__).resolve().parent.parent/'web'
ASSETS = {'/': 'index.html', '/index.html':'index.html', '/app.js':'app.js', '/app.css':'app.css'}

class Harness:
    def __init__(self, clock=__import__('time').time):
        self.clock=clock; self.sessions=SessionDirectory(clock); self.reset()
    def reset(self, writes=False):
        self.store=Store(allow_writes=writes,clock=self.clock,sessions=self.sessions)
        self.sessions.approvals.clear(); self.store.rate_limit_once=False
    def identity(self, handler):
        auth=handler.headers.get('Authorization','')
        identity=self.sessions.authenticate(auth[7:]) if auth.startswith('Bearer ') else None
        if not identity: raise Unauthorized()
        return identity
    def dispatch(self, method, path, body, handler=None):
        route=urllib.parse.urlparse(path).path; query=urllib.parse.parse_qs(urllib.parse.urlparse(path).query)
        if route=='/v1/health': return self.store.public_state()
        if method=='POST' and route=='/v1/session':
            from .auth import USERS
            if body.get('identity') not in USERS or USERS[body['identity']]['revoked']: raise Unauthorized()
            return self.sessions.issue_session(body.get('identity','partner'))
        if method=='POST' and route=='/v1/harness/run':
            from .stages import run_all
            return run_all()
        if method=='POST' and route=='/v1/harness/write-mode':
            # This toggles only the in-memory test store; it cannot enable a real connector.
            self.reset(bool(body.get('enabled'))); return self.store.public_state()
        identity=self.identity(handler)
        if method=='GET' and route=='/v1/search':
            if self.store.rate_limit_once:
                self.store.rate_limit_once=False; error=Conflict('Fixture rate limit'); error.status=429; error.retry_after='.02'; raise error
            return self.store.search(identity,query.get('workspace',['atlas'])[0],query.get('query',[''])[0],query.get('cursor',[None])[0],query.get('limit',[3])[0])
        if method=='GET' and route.startswith('/v1/document/'):
            version=query.get('version',[None])[0]
            return self.store.retrieve(identity,urllib.parse.unquote(route.split('/')[-1]),int(version) if version else None)
        if method=='GET' and route.startswith('/v1/content/'):
            return self.store.retrieve(identity,urllib.parse.unquote(route.split('/')[-1]))['content_base64']
        if method=='POST' and route=='/v1/reviews/pin': return self.store.pin_review(identity,body['document_id'])
        if method=='POST' and route=='/v1/reviews/validate': return {'stale':self.store.review_is_stale(identity,body['document_id'])}
        if method=='POST' and route=='/v1/approval':
            self.store.retrieve(identity,body['document_id'],int(body['version']),record_read=False)
            return self.sessions.issue_approval(identity,body['document_id'],int(body['version']),body['action'],body.get('reason',''))
        if method=='POST' and route=='/v1/comment':
            return self.store.add_comment(identity,body['document_id'],int(body['version']),body['approval_token'],body.get('comment',''),body['idempotency_key'])
        if method=='POST' and route=='/v1/version':
            return self.store.create_version(identity,body['document_id'],int(body['base_version']),body['approval_token'],body.get('note',''),body['idempotency_key'],body.get('drop_after_commit',False))
        if method=='GET' and route.startswith('/v1/jobs/'): return self.store.job(identity,urllib.parse.unquote(route.split('/')[-1]))
        if method=='GET' and route=='/v1/audit': return {'valid':self.store.audit.verify(),'events':self.store.audit.public(),'synthetic':True}
        raise Missing()

class Handler(BaseHTTPRequestHandler):
    server_version='MeridianPrivateFixture/1.0'
    def log_message(self,*args): pass
    def send_json(self,data,status=200,extra_headers=None):
        payload=(json.dumps(data,ensure_ascii=False)+'\n').encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(payload)))
        for k,v in (extra_headers or {}).items(): self.send_header(k,v)
        self.end_headers();self.wfile.write(payload)
    def do_GET(self):
        path=urllib.parse.urlparse(self.path).path
        if path in ASSETS:
            data=(WEB/ASSETS[path]).read_bytes();ctype='text/css' if path.endswith('.css') else 'application/javascript' if path.endswith('.js') else 'text/html'
            self.send_response(200);self.send_header('Content-Type',ctype+'; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
        self.handle_api('GET')
    def do_POST(self): self.handle_api('POST')
    def handle_api(self,method):
        try:
            raw=self.rfile.read(int(self.headers.get('Content-Length','0'))) if method=='POST' else b'{}'
            body=json.loads(raw or b'{}');assert isinstance(body,dict)
            if len(raw)>65536: raise ValueError()
            result=self.server.harness.dispatch(method,self.path,body,self);self.send_json(result)
        except (Denied,Missing,Unauthorized,Conflict,PermissionError,ValueError,AssertionError) as error:
            status=getattr(error,'status',403 if isinstance(error,(PermissionError,ValueError,AssertionError)) else 500)
            self.send_json({'error':'FIXTURE_RATE_LIMIT' if status==429 else getattr(error,'code','ACCESS_DENIED') if status in [401,403,404,409] else 'INVALID_REQUEST','message':'Request denied or not found' if status in [401,403,404] else 'Fixture request requires review'},status,{'Retry-After':getattr(error,'retry_after','.02')} if status==429 else None)
        except UnknownOutcome as error:
            self.send_json({'error':'OUTCOME_UNKNOWN','job_id':error.job_id,'message':str(error)},409)
        except Exception as error:
            self.send_json({'error':'INVALID_REQUEST','message':'Fixture request requires review'},500)

def make_server(port=8099, clock=None):
    server=ThreadingHTTPServer(('127.0.0.1',int(port)),Handler);server.harness=Harness(clock or __import__('time').time);return server
