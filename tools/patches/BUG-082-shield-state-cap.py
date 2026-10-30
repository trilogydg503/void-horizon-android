"""BUG-082: tabs that never bound a page must not exhaust ShieldController's 128 page states.

When the cap is reached, forget the oldest state of a tab that has no bound session (failed
loads, downloads, closed tabs) instead of ignoring every new tab. Bound tabs keep theirs; a
forgotten tab that binds later still uses the page snapshot its BIND carries.
"""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt", [
    ('''        if (states.size >= 128 && page.tabId !in states) return
''', '''        if (states.size >= 128 && page.tabId !in states) {
            // BUG-082: never-bound tabs (failed loads, downloads) used to fill the map for good.
            val bound = bindings.values.toSet()
            states.keys.firstOrNull { it !in bound }?.let { states.remove(it) } ?: return
        }
'''),
])])
