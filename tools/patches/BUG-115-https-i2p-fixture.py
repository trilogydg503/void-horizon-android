"""BUG-115 fixture: the .i2p window case uses https, so only Horizon Shield's fresh-window check can stop its first
request (a private http:// one is upgraded by Shield's transport rule, and the throwaway window denies that
redirect itself). The .onion case stays http:// and covers that path."""
from patch_support import apply

apply([
    ("tools/fixtures/popup_fixtures.py", [
        ('''        "i2p": f"report(window.open('http://vhfixture{run.lower()}.i2p/x','_blank'))",''',
         '''        "i2p": f"report(window.open('https://vhfixture{run.lower()}.i2p/x','_blank'))",'''),
    ]),
])
