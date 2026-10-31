"""Server evidence must reject an inspector-triggered reload, a leaked blocked request and stray runs."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_request_inspector import ALLOWED, DOCUMENTS, audit


def row(run, path, dest='script'):
    return dict(path=f'{path}?run={run}&case=x', sec_fetch_dest=dest)


class RequestInspectorAuditTest(unittest.TestCase):
    def complete(self):
        rows = []
        for run, documents in DOCUMENTS.items():
            for _ in range(documents):
                rows.append(row(run, '/cold.html', 'document'))
                rows.extend(row(run, path) for path in ALLOWED)
        return rows

    def test_complete_evidence(self):
        self.assertTrue(all(ok for _, ok, _ in audit(self.complete())))

    def test_fail_closed(self):
        complete = self.complete()
        for rows in ([],
                     complete + [row('insp-cold', '/cold.html', 'document')] + [row('insp-cold', p) for p in ALLOWED],
                     complete + [row('insp-cold', '/ads/blocked.js')],
                     complete + [row('insp-private', '/track/beacon', 'empty')],
                     complete[1:],
                     complete + [row('insp-other', '/cold.html', 'document')]):
            self.assertFalse(all(ok for _, ok, _ in audit(rows)), rows[-1:] if rows else rows)


if __name__ == '__main__':
    unittest.main()
