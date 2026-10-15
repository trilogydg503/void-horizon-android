"""Only the opted-in loopback fixture target is treated as public to test ordinary web origins.

Without this, LNA's default deny prevents the allowed control from reaching the
server, so zero ad arrivals do not establish Shield prevention. Never enabled
in normal startup or release (same debuggable + instrumentation guard as DNS).
Pref defined in modules/libpref/init/StaticPrefList.yaml at the pinned Gecko tag.
"""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
    ('                prefs += EnginePref("network.dns.localDomains", "one.vh-http.invalid,two.vh-http.invalid,stale.vh-http.invalid,restart.vh-http.invalid,slow.vh-http.invalid")',
     '                prefs += EnginePref("network.dns.localDomains", "one.vh-http.invalid,two.vh-http.invalid,stale.vh-http.invalid,restart.vh-http.invalid,slow.vh-http.invalid")\n                // Owned fixture only: the allowed cross-origin control must not be stopped by LNA.\n                prefs += EnginePref("network.lna.address_space.public.override", "127.0.0.1:8712")'),
])])
