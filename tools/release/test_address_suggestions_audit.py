"""Server evidence must reject any typed-only arrival, a missing tap load and stray runs."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_address_suggestions import audit


def doc(run, path='/history/page.html', dest='document'):
    return dict(path=f'{path}?run={run}', sec_fetch_dest=dest)


class AddressSuggestionsAuditTest(unittest.TestCase):
    def complete(self):
        return [doc('sg-seed'), doc('sg-away'), doc('sg-seed'), doc('sg-seed2')]

    def test_complete_evidence(self):
        self.assertTrue(all(ok for _, ok, _ in audit(self.complete())))

    def test_fail_closed(self):
        for rows in ([],
                     self.complete()[:2],  # the tapped suggestion never loaded
                     self.complete() + [doc('sg-typed')],  # typing reached the server
                     self.complete() + [doc('sg-private', dest='empty')],
                     self.complete() + [doc('sg-off', path='/favicon.ico')],
                     self.complete() + [doc('sg-seed')],  # an extra load
                     self.complete()[:3] + [doc('sg-seed2', dest='iframe')],
                     self.complete() + [doc('sg-other')]):
            self.assertFalse(all(ok for _, ok, _ in audit(rows)), rows)


if __name__ == '__main__':
    unittest.main()
