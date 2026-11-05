"""Keep only the waiting page's session active during a media handoff, so its timers run."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt", [
        (" * its next track (a site's up-next countdown). The page alone decides; nothing here plays.\n",
         " * its next track (a site's up-next countdown). The page alone decides; nothing here plays.\n"
         " * BUG-106: that page's session is active for the wait. Once its media ends, Gecko otherwise\n"
         " * throttles or suspends a hidden page's timers, which stalls the page's own countdown.\n"),
        ("    private var handoff = false\n",
         "    private var handoff = false\n"
         "    private var handoffSession: GeckoSession? = null\n"),
        ("        wakeLock.acquire(HANDOFF_MS)\n",
         "        wakeLock.acquire(HANDOFF_MS)\n"
         "        handoffSession = owner?.also { it.setActive(true) }\n"),
        ("        if (wakeLock.isHeld) wakeLock.release()\n",
         "        if (wakeLock.isHeld) wakeLock.release()\n"
         "        // GeckoView reactivates the session it shows when its surface returns.\n"
         "        handoffSession?.takeIf { it.isOpen }?.setActive(false)\n"
         "        handoffSession = null\n"),
    ]),
])
