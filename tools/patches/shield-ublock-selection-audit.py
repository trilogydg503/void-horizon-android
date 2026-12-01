"""The list-selection server audit expects uBlock filters in every download plan (owner request
2026-12-01: uBlock filters is part of every Balanced/Strict set). Found by the full phone run."""
from patch_support import apply

apply([
    ("tools/fixtures/verify_list_selection.py", [
        ('''    plans = {'ok-209901010021': {'easyprivacy.txt'}, 'ok-209901010022': {'easylist.txt'},
             'ok-209901010023': {'easylist.txt', 'fanboy-annoyance.txt'}}''',
         '''    # uBlock filters is in every set (owner request 2026-12-01), so every plan downloads it.
    plans = {'ok-209901010021': {'easyprivacy.txt', 'ublock-filters.txt'},
             'ok-209901010022': {'easylist.txt', 'ublock-filters.txt'},
             'ok-209901010023': {'easylist.txt', 'fanboy-annoyance.txt', 'ublock-filters.txt'}}'''),
    ]),
])
