"""Remove the unneeded LNA hypothesis: logs prove the pixel-named control matched a filter.

Use the existing allowed photo.gif control instead; do not bypass an independent
security boundary merely to make a fixture pass. DNS mapping remains debug-only.
"""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
    ('                prefs += EnginePref("network.dns.localDomains", "one.vh-http.invalid,two.vh-http.invalid,stale.vh-http.invalid,restart.vh-http.invalid,slow.vh-http.invalid")\n                // Owned fixture only: the allowed cross-origin control must not be stopped by LNA.\n                prefs += EnginePref("network.lna.address_space.public.override", "127.0.0.1:8712")',
     '                prefs += EnginePref("network.dns.localDomains", "one.vh-http.invalid,two.vh-http.invalid,stale.vh-http.invalid,restart.vh-http.invalid,slow.vh-http.invalid")'),
])])
