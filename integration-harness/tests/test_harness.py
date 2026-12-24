"""Standard-library regressions: python3 -m unittest discover -s tests -v."""
import unittest
from harness.fixtures import FIXTURES, checksum
from harness.auth import SessionDirectory, USERS
from harness.store import Store, Denied, Conflict, Missing


class FixtureTests(unittest.TestCase):
    def test_manifest_counts(self):
        s=Store();m=s.fixture_manifest
        self.assertEqual(m['unique_documents'],len(s.latest));self.assertEqual(m['documents'],13);self.assertEqual(m['versions'],14)
        self.assertEqual(s.row('atlas-large')['bytes'],(FIXTURES/s.row('atlas-large')['file']).stat().st_size)
    def test_all_files_checksummed(self):
        m=Store().fixture_manifest
        for row in m['fixture_versions']:
            self.assertEqual(checksum((FIXTURES/row['file']).read_bytes()),row['sha256'])
            self.assertTrue(row['synthetic']);self.assertTrue(row['watermark'])
    def test_large_pdf(self):
        self.assertGreater((FIXTURES/'content/atlas-large-v1.pdf').stat().st_size,1000000)
    def test_original_not_overwritten(self):
        s=Store();base=dict(s.row('atlas-spa'));self.assertEqual(s.retrieve('partner','atlas-spa',11)['document']['version'],11)
        self.assertEqual(base['sha256'],s.row('atlas-spa')['sha256'])


class IdentityTests(unittest.TestCase):
    def test_matrix(self):
        s=Store()
        for identity,allowed in [('partner',True),('associate',False),('client',False),('admin',False)]:
            self.assertEqual(s.visible(identity,s.row('atlas-internal')),allowed,identity)
        self.assertFalse(s.visible('admin',s.row('atlas-spa')))
        self.assertFalse(s.visible('associate',s.row('atlas-spa')))
        self.assertFalse(s.visible('associate',s.row('atlas-spm')))
        self.assertTrue(s.visible('partner',s.row('atlas-spm')))
        self.assertTrue(s.visible('partner',s.row('atlas-spa')))
        self.assertTrue(s.visible('client',s.row('client-summary')))
        self.assertTrue(s.visible('client',s.row('client-consent')))
        self.assertFalse(s.visible('client',s.row('atlas-spa')))
    def test_workspace_entitlement(self):
        s=Store()
        with self.assertRaises(Denied):s.authorize_workspace('client','atlas')
        with self.assertRaises(Denied):s.authorize_workspace('admin','atlas')


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.now=1000;self.dir=SessionDirectory(clock=lambda:self.now);self.store=Store(allow_writes=True,clock=lambda:self.now,sessions=self.dir)
    def test_owner_expiry_scope_and_replay(self):
        token=self.dir.issue_approval('partner','atlas-board',2,'comment','Synthetic reason')['approval_token']
        with self.assertRaises(PermissionError):self.dir.consume_approval('associate',token,'atlas-board',2,'comment')
        with self.assertRaises(PermissionError):self.dir.consume_approval('partner',token,'atlas-board',2,'new_version')
        self.now=1120
        with self.assertRaises(PermissionError):self.dir.consume_approval('partner',token,'atlas-board',2,'comment')
    def test_single_use_and_idempotency(self):
        token=self.dir.issue_approval('partner','atlas-board',2,'comment','Synthetic reason')['approval_token']
        r=self.store.add_comment('partner','atlas-board',2,token,'fictional','same-key-123')
        self.assertEqual(self.store.add_comment('partner','atlas-board',2,'unused','fictional','same-key-123')['job_id'],r['job_id'])
        with self.assertRaises(PermissionError):self.store.add_comment('partner','atlas-board',2,token,'fictional','other-key-123')
        self.assertTrue(self.store.audit.verify())
    def test_nonhuman_admin_and_forged_tokens(self):
        with self.assertRaises(PermissionError):self.dir.issue_approval('admin','atlas-board',2,'comment','reason')
        with self.assertRaises(PermissionError):self.dir.consume_approval('partner','forged','atlas-board',2,'comment')
    def test_no_cross_actor_idempotency(self):
        token=self.dir.issue_approval('partner','atlas-board',2,'comment','reason')['approval_token'];self.store.add_comment('partner','atlas-board',2,token,'note','comment-key-001')
        with self.assertRaises(Missing):self.store.job('associate','comment-key-001')
        with self.assertRaises(Conflict):self.store.add_comment('associate','atlas-board',2,'unused','note','comment-key-001')
    def test_write_gate_default(self):
        s=Store()
        with self.assertRaises(Denied):s.add_comment('partner','atlas-board',2,'invalid','note','comment-key-001')


if __name__=='__main__':unittest.main()
