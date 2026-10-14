"""Reject page consent before a trusted UI navigation queues any engine work."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [(
    '    fun load(target: String) {\n        if (!open) return\n        restoreUrl = null',
    '    fun load(target: String) {\n        if (!open) return\n'
    '        permissions.navigate("") // BUG-032: reject old-document consent synchronously.\n'
    '        restoreUrl = null',
), (
    '    fun goBack() = session.goBack()\n    fun goForward() = session.goForward()\n    fun reload() {\n        when {',
    '    fun goBack() { permissions.navigate(""); session.goBack() }\n'
    '    fun goForward() { permissions.navigate(""); session.goForward() }\n'
    '    fun reload() {\n        permissions.navigate("") // BUG-032: a queued reload cannot retain a consent prompt.\n'
    '        when {',
)])])
