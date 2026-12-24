"""Tamper-evident local fixture audit, not a durable signed production receipt."""
import hashlib, json

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()

class AuditLedger:
    def __init__(self):
        self.records = [{'sequence': 0, 'event': 'genesis', 'previous_hash': '0'*64}]
        self.records[0]['checksum'] = hashlib.sha256(canonical(self.records[0])).hexdigest()
    def append(self, event, **fields):
        previous = self.records[-1]
        payload = dict(fields, event=event, sequence=len(self.records), previous_hash=previous['checksum'])
        row = dict(payload, checksum=hashlib.sha256(canonical(payload)).hexdigest())
        self.records.append(row)
        return row
    def verify(self):
        previous = '0'*64
        for i, row in enumerate(self.records):
            copy = dict(row); expected = copy.pop('checksum')
            if i != row['sequence'] or row['previous_hash'] != previous or hashlib.sha256(canonical(copy)).hexdigest() != expected:
                return False
            previous = expected
        return True
    def public(self):
        return [r for r in self.records[1:]]
