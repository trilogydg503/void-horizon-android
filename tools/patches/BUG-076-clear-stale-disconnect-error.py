"""BUG-076: a reconnected Shield control port clears the stale "controls disconnected" error.

When Shield's background restarts (fresh GeckoView 159 profile; BUG-073 re-enable), the old
port's onDisconnect sets the error, then the new port connects and works, but the panel kept
saying "Shield controls disconnected. Site status is unavailable." Only that disconnect
message is cleared; other errors keep their own lifecycle.
"""
from patch_support import apply
apply([('app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt', [
    (
        '        port?.disconnect()\n        port = candidate\n        connected = true\n',
        '        port?.disconnect()\n        port = candidate\n        connected = true\n'
        '        // BUG-076: a working reconnection replaces the previous port\'s disconnect notice.\n'
        '        if (error == DISCONNECTED) error = null\n',
    ),
    (
        '                error = "Shield controls disconnected. Site status is unavailable."\n',
        '                error = DISCONNECTED\n',
    ),
    (
        '    companion object { const val ID = "horizon-shield@voidhorizon.browser" }\n',
        '    companion object {\n'
        '        const val ID = "horizon-shield@voidhorizon.browser"\n'
        '        const val DISCONNECTED = "Shield controls disconnected. Site status is unavailable."\n'
        '    }\n',
    ),
])])
