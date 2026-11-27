"""Server evidence must reject a typed-only or pasted arrival, a missing Go load and stray runs."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_inline_autocomplete import audit


def doc(run, path='/history/page.html', dest='document'):
    return dict(path=f'{path}?run={run}', sec_fetch_dest=dest)


class InlineAutocompleteAuditTest(unittest.TestCase):
    def complete(self):
        return [doc('ia-seed'), doc('ia-away'), doc('ia-seed'), doc('ia-gboard'), doc('ia-g'), doc('ia-seed3')]

    def test_complete_evidence(self):
        self.assertTrue(all(ok for _, ok, _ in audit(self.complete())))

    def test_fail_closed(self):
        for rows in ([],
                     self.complete()[:2] + self.complete()[3:],  # Go on the completion never loaded
                     self.complete() + [doc('ia-s')],  # the typed prefix reached the server
                     self.complete() + [doc('ia-gb', dest='empty')],  # the paste reached it
                     self.complete() + [doc('ia-g', path='/favicon.ico')],
                     self.complete() + [doc('ia-seed3')],  # an extra load
                     self.complete()[:5] + [doc('ia-seed3', dest='iframe')],
                     self.complete() + [doc('ia-other')]):
            self.assertFalse(all(ok for _, ok, _ in audit(rows)), rows)


if __name__ == '__main__':
    unittest.main()
