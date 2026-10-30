"""Missing evidence, speculative loads, reloads and extra pauses fail import verification."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_bookmark_import import audit


class ImportAuditTest(unittest.TestCase):
    def rows(self):
        return [dict(path='/history/page.html?run=bmimport-control', sec_fetch_dest='document'),
                dict(path='/media-bg.html?run=bmimport-media', sec_fetch_dest='document')] + [
                    dict(path='/ok/media-report?run=bmimport-media&ev=tick&paused=false&t=' + t) for t in ('1.0','3.0')
                ] + [dict(path='/ok/media-report?run=bmimport-media&ev=pause')]
    def test_positive(self):
        self.assertTrue(all(ok for _, ok in audit(self.rows())))
    def test_missing_open_reload_and_pause_fail(self):
        for rows in ([], self.rows()[1:], self.rows() + [self.rows()[0]],
                     self.rows() + [dict(path='/x?run=bmimport-never-open')], self.rows() + [self.rows()[-1]]):
            self.assertFalse(all(ok for _, ok in audit(rows)))


if __name__ == '__main__':
    unittest.main()
