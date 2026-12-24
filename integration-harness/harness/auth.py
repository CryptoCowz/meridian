"""Fixture identities and approval gates. Tokens are never real iManage credentials."""
import base64, hashlib, hmac, json, secrets, time

USERS = {
    'partner': {'name': 'Maya Chen', 'role': 'partner', 'workspaces': ['atlas'], 'allow_privileged': True, 'spm_enforced': True, 'revoked': False, 'content_access': True},
    'associate': {'name': 'Jordan Lee', 'role': 'associate', 'workspaces': ['atlas'], 'allow_privileged': False, 'spm_enforced': False, 'revoked': False, 'content_access': True},
    'client': {'name': 'Client Reviewer', 'role': 'client', 'workspaces': ['client-room'], 'allow_privileged': False, 'spm_enforced': False, 'revoked': False, 'content_access': True},
    'admin': {'name': 'Fixture Administrator', 'role': 'administrator', 'workspaces': [], 'allow_privileged': False, 'spm_enforced': False, 'revoked': False, 'content_access': False},
    'revoked': {'name': 'Revoked Session', 'role': 'associate', 'workspaces': ['atlas'], 'allow_privileged': False, 'spm_enforced': False, 'revoked': True, 'content_access': True},
}

class SessionDirectory:
    def __init__(self, clock=time.time):
        self.clock = clock
        self.sessions = {}
        self.approvals = {}
        self.secret = secrets.token_bytes(32)
    def issue_session(self, identity):
        if identity not in USERS or USERS[identity]['revoked']: raise PermissionError('Unknown or revoked fixture identity')
        token = secrets.token_urlsafe(32)
        self.sessions[token] = {'identity': identity, 'expires': self.clock() + 3600}
        return {'access_token': token, 'token_type': 'Bearer', 'expires_in': 3600, 'synthetic': True, 'identity': identity}
    def authenticate(self, token):
        session = self.sessions.get(token)
        if not session or USERS[session['identity']]['revoked'] or session['expires'] <= self.clock():
            return None
        return session['identity']
    def _signature(self, body):
        return hmac.new(self.secret, body, hashlib.sha256).hexdigest()
    def issue_approval(self, identity, document_id, base_version, action, reason):
        user = USERS.get(identity)
        if not user or not user['content_access'] or user['role'] not in ['partner', 'associate', 'client']:
            raise PermissionError('Only an approved human test actor may authorize a write')
        if not reason.strip():
            raise ValueError('A human approval reason is required')
        if len(self.approvals) >= 50: raise PermissionError('Fixture approval capacity reached')
        payload = {'approval_id': secrets.token_urlsafe(12), 'actor': identity, 'document_id': document_id, 'base_version': base_version, 'action': action, 'reason': reason, 'expires': self.clock() + 120, 'used': False, 'synthetic': True}
        body = base64.urlsafe_b64encode(json.dumps(payload, sort_keys=True).encode()).decode()
        token = body + '.' + self._signature(body.encode())
        self.approvals[payload['approval_id']] = payload
        return {'approval_token': token, 'approval_id': payload['approval_id'], 'expires_in': 120}
    def consume_approval(self, identity, token, document_id, base_version, action):
        try:
            body, sig = token.split('.', 1)
            if not hmac.compare_digest(self._signature(body.encode()), sig): raise ValueError()
            payload = json.loads(base64.urlsafe_b64decode(body))
        except Exception:
            raise PermissionError('Invalid human approval token')
        approval = self.approvals.get(payload['approval_id'])
        if not approval or approval['actor'] != identity or approval['used'] or approval['expires'] <= self.clock():
            raise PermissionError('Human approval is expired or already used')
        if (approval['document_id'], approval['base_version'], approval['action']) != (document_id, base_version, action):
            raise PermissionError('Approval does not match the requested document and version')
        approval['used'] = True
        return approval
