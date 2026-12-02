"""BUG-115 follow-up: Shield reports its separate-network cancel like other blocks (debug builds log it for
normal tabs only, never for private ones), and a redirect fixture.

Fixture: case hopi2p, window.open(/popup-hop-i2p) -> 302 http://vhfixture<run>.i2p/x. On the phone that
redirect is refused by the pop-up tab's own navigation policy (redirects reach onLoadRequest; only a
window's first load does not), which shows the separate-network notice; PrivateWindowRefusalTest checks it."""
from patch_support import apply

apply([
    ("tools/shield/src/background.js", [
        ('''      // BUG-115: a page-opened window to .onion/.i2p never makes a request (no lookup of the name).
      popupTabs.delete(details.tabId);
''', '''      // BUG-115: a page-opened window to .onion/.i2p never makes a request (no lookup of the name).
      popupTabs.delete(details.tabId);
      if (!details.incognito) report({ event: "BLOCK", type: "separate-network", incognito: false, url: details.url });
'''),
    ]),
    ("tools/fixtures/popup_fixtures.py", [
        ('''        "i2p": f"report(window.open('http://vhfixture{run.lower()}.i2p/x','_blank'))",
''', '''        "i2p": f"report(window.open('http://vhfixture{run.lower()}.i2p/x','_blank'))",
        "hopi2p": f"report(window.open('{AD}/popup-hop-i2p?run={run}','_blank'))",
'''),
        ('''    if parts.path == "/popup-hop":
''', '''    if parts.path == "/popup-hop-i2p":
        return 302, "text/plain", b"", {"Location": f"http://vhfixture{run.lower()}.i2p/x"}
    if parts.path == "/popup-hop":
'''),
    ]),
    ("tools/fixtures/verify_private_refusals.py", [
        ('''    if not hits("pwnormal", "/popup-case.html"):
        failures.append("pwnormal: the opener page never loaded")
''', '''    if not hits("pwnormal", "/popup-case.html"):
        failures.append("pwnormal: the opener page never loaded")
    if not hits("pwhop", "/popup-hop-i2p"):
        failures.append("pwhop: the pop-up's first hop never arrived (nothing was tested)")
'''),
    ]),
])
