"""Shield 0.6.0 follow-up: the list-selection audit (shield-ublock-selection-audit.py) expects uBlock
filters in every download plan; its host test's sample evidence predated that. The samples now include it,
and a plan without it must fail."""
from patch_support import apply

apply([
    ("tools/release/test_list_selection_audit.py", [
        ('''            ('ok-209901010021', ['easyprivacy.txt']), ('ok-209901010022', ['easylist.txt']),
            ('ok-209901010023', ['easylist.txt', 'fanboy-annoyance.txt'])) for file in files]''',
         '''            ('ok-209901010021', ['easyprivacy.txt', 'ublock-filters.txt']),
            ('ok-209901010022', ['easylist.txt', 'ublock-filters.txt']),
            ('ok-209901010023', ['easylist.txt', 'fanboy-annoyance.txt', 'ublock-filters.txt'])) for file in files]'''),
        ('''        self.assertTrue(audit(requests + [{'path':'/media-bg.html?run=sel-media'}], lists))
''', '''        self.assertTrue(audit(requests + [{'path':'/media-bg.html?run=sel-media'}], lists))

    def test_missing_ublock_filters_download_fails(self):
        requests, lists = self.rows()
        self.assertTrue(audit(requests, [row for row in lists if row['file'] != 'ublock-filters.txt']))
'''),
    ]),
])
