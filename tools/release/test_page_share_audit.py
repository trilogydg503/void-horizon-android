"""The share audit must refuse missing evidence, reloads and paused media."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_page_share import audit


class ShareAuditTest(unittest.TestCase):
    def rows(self):
        return [dict(run=run, path=path, dest='document') for run, path in
                [('share-copy', '/link.html'), ('share-private', '/link.html'), ('share-media', '/media.html')]] + [
                dict(run='share-media', case='media', value='t=5.0 paused=false')]

    def test_complete_evidence_passes(self):
        self.assertTrue(all(ok for _, ok, _ in audit(self.rows())))

    def test_absent_reload_and_pause_fail(self):
        for rows in [[], self.rows() + [self.rows()[0]], self.rows()[:-1] +
                     [dict(run='share-media', case='media', value='t=5.0 paused=true')]]:
            self.assertFalse(all(ok for _, ok, _ in audit(rows)))
