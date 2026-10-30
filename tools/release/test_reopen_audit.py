"""Server evidence must reject a missing second load, blocked arrivals and autoplay."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_reopen_tabs import audit


class ReopenAuditTest(unittest.TestCase):
    def shield(self):
        return [dict(path=p+'?run=reopen-shield') for p in ['/cold.html','/ok/control','/cold.html','/ok/control']]
    def media(self):
        return [dict(run='reopen-media',case='reopen',value=v) for v in ['blocked initial','playing changed','blocked initial']]
    def test_complete_evidence(self):
        self.assertTrue(all(ok for _,ok,_ in audit(self.shield(),self.media())))
    def test_fail_closed(self):
        for shield,media in [(self.shield()[:2],self.media()),
                             (self.shield()+[dict(path='/ads/leak?run=reopen-shield')],self.media()),
                             (self.shield(),self.media()+[dict(run='reopen-media',case='reopen',value='autoplay')]),([],[])]:
            self.assertFalse(all(ok for _,ok,_ in audit(shield,media)))
