"""Image-fetch evidence must reject a cookie or Referer, a blocked arrival, an extra hop and stray fetches."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_image_actions import APP_FETCHES, PAGE_LOADS, REDIRECT_LIMIT, audit


def row(run, path, case, cookie=False, referer=False):
    return dict(run=run, path=path, case=case, cookie=cookie, referer=referer)


class ImageActionsAuditTest(unittest.TestCase):
    def complete(self):
        rows = [row(run, path, case) for run, (path, case) in APP_FETCHES.items()]
        rows += [row(run, '/img.png', 'image', cookie=True) for run in PAGE_LOADS]
        rows += [row(run, '/link.html', '', cookie=False) for run in PAGE_LOADS]
        rows += [row('ia-redirect-blocked', '/pic/redirect', 'hop1'),
                 row('ia-redirect', '/pic/redirect', 'hop1'), row('ia-redirect', '/pic/ok.png', 'hop2'),
                 row('ia-busy', '/pic/big.png', 'first'),
                 row('ia-blocked', '/ok/report', 'contextmenu')]
        rows += [row('ia-loop', '/pic/loop', 'loop') for _ in range(REDIRECT_LIMIT + 1)]
        return rows

    def test_complete_evidence(self):
        results = audit(self.complete())
        self.assertTrue(all(ok for _, ok, _ in results), [r for r in results if not r[1]])

    def test_fail_closed(self):
        complete = self.complete()
        for rows in ([],
                     [r for r in complete if r['run'] != 'ia-dl' or r['cookie']],
                     complete + [row('ia-copy', '/img.png', 'image')],
                     [dict(r, referer=True) if r['run'] == 'ia-svg' else r for r in complete],
                     [dict(r, cookie=True) if r['run'] == 'ia-big' else r for r in complete],
                     [r for r in complete if r['run'] != 'ia-private' or not r['cookie']],
                     complete + [row('ia-blocked', '/beacon.js', 'direct')],
                     complete + [row('ia-redirect-blocked', '/beacon.js', 'hop2')],
                     complete + [row('ia-redirect', '/pic/ok.png', 'hop2')],
                     complete + [row('ia-loop', '/pic/loop', 'loop')],
                     complete + [row('ia-insecure', '/pic/ok.png', '')],
                     complete + [row('ia-busy', '/pic/ok.png', 'second')],
                     complete + [row('ia-photo', '/pic/photo', 'second', cookie=True)]):
            self.assertFalse(all(ok for _, ok, _ in audit(rows)), rows[-1:] if rows else rows)


if __name__ == '__main__':
    unittest.main()
