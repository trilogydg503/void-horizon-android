"""Selection audit rejects absent evidence, disabled-list downloads and playback stops."""
import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'fixtures'))
from verify_list_selection import audit


class SelectionAuditTest(unittest.TestCase):
    def rows(self):
        requests = []
        for run in ('sel-all', 'sel-noads', 'sel-notrackers', 'sel-private', 'sel-restart'):
            el, ep = ('0', '1') if run == 'sel-noads' else ('1', '1') if run == 'sel-all' else ('1', '0')
            tail = f'?run={run}&el={el}&ep={ep}&fb=0&probe='
            requests.append({'path': '/ok/selection.gif' + tail + 'ok'})
            requests.append({'path': '/strict/probe.gif' + tail + 'fb'})
            if el == '0': requests.append({'path': '/advertising/banners/photo.gif' + tail + 'el'})
            if ep == '0': requests.append({'path': '/a8c-analytics.js/photo.gif' + tail + 'ep'})
        requests += [{'path': '/media-bg.html?run=sel-media'}] + [
            {'path': '/ok/media-report?run=sel-media&ev=tick&paused=false&t=' + t} for t in ('1.0', '3.0')
        ] + [{'path': '/ok/media-report?run=sel-media&ev=pause'}]
        lists = [{'scenario': scenario, 'file': file, 'method': 'GET'} for scenario, files in (
            ('ok-209901010021', ['easyprivacy.txt', 'ublock-filters.txt']),
            ('ok-209901010022', ['easylist.txt', 'ublock-filters.txt']),
            ('ok-209901010023', ['easylist.txt', 'fanboy-annoyance.txt', 'ublock-filters.txt'])) for file in files]
        return requests, lists

    def test_complete_evidence(self):
        self.assertEqual([], audit(*self.rows()))

    def test_missing_duplicate_and_blocked_arrival_fail(self):
        requests, lists = self.rows()
        for bad in ([], requests[1:], requests + [requests[0]],
                    requests + [{'path': '/advertising/banners/photo.gif?run=sel-all&probe=el'}]):
            self.assertTrue(audit(bad, lists))

    def test_disabled_download_and_media_pause_fail(self):
        requests, lists = self.rows()
        self.assertTrue(audit(requests, lists + [{'scenario':'ok-209901010021','file':'easylist.txt','method':'GET'}]))
        self.assertTrue(audit(requests + [{'path':'/ok/media-report?run=sel-media&ev=pause'}], lists))
        self.assertTrue(audit(requests + [{'path':'/media-bg.html?run=sel-media'}], lists))

    def test_missing_ublock_filters_download_fails(self):
        requests, lists = self.rows()
        self.assertTrue(audit(requests, [row for row in lists if row['file'] != 'ublock-filters.txt']))


if __name__ == '__main__':
    unittest.main()
