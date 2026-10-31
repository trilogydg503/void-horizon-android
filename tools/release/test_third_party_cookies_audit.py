"""Server evidence must reject a leaked cookie, a missing phase, a repeat and stray runs."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from cookie_fixtures import observed
from verify_third_party_cookies import EXPECTED, FRAME, audit


def row(run, dest, cookie, path=FRAME):
    return dict(path=f'{path}?run={run}&name=x', sec_fetch_dest=dest, tp_cookie=cookie)


class ThirdPartyCookiesAuditTest(unittest.TestCase):
    def complete(self):
        return [row(run, dest, cookie) for run, (dest, cookie) in EXPECTED.items()]

    def test_complete_evidence(self):
        self.assertTrue(all(ok for _, ok, _ in audit(self.complete())))

    def test_fail_closed(self):
        complete = self.complete()
        for rows in ([],
                     complete[1:],  # a phase never reached the server
                     [row('c3-blk-again', 'iframe', '1') if r['path'].startswith(f'{FRAME}?run=c3-blk-again&') else r
                      for r in complete],  # blocking leaked the cookie
                     [row('c3-iso-direct', 'document', '1') if r['path'].startswith(f'{FRAME}?run=c3-iso-direct&') else r
                      for r in complete],  # isolation leaked to the top-level site
                     [row('c3-iso-again', 'document', '1') if r['path'].startswith(f'{FRAME}?run=c3-iso-again&') else r
                      for r in complete],  # wrong context
                     complete + [row('c3-iso-set', 'iframe', 'empty')],  # a repeat
                     complete + [row('c3-other', 'iframe', 'empty')],
                     [dict(r, tp_cookie='missing') if 'c3-piso-again' in r['path'] else r for r in complete]):
            self.assertFalse(all(ok for _, ok, _ in audit(rows)), rows)

    def test_only_the_synthetic_cookie_is_reported(self):
        query = {'name': ['abc']}
        self.assertEqual('empty', observed('', query))
        self.assertEqual('empty', observed('session=secret; other=1', query))
        self.assertEqual('1', observed('session=secret; vh3p-abc=1', query))
        self.assertEqual('unexpected', observed('vh3p-abc=secret', query))


if __name__ == '__main__':
    unittest.main()
