"""BUG-083: page generations are per Shield background instance; forget them on a new connection.

After Gecko restarts Shield, its generations start again from 1, so states kept from the
previous instance rejected every newer page of an open tab. A new control port now clears
the states and asks for a fresh snapshot of every bound tab.
"""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt", [
    ('''        if (error == DISCONNECTED) error = null
''', '''        if (error == DISCONNECTED) error = null
        // BUG-083: generations count per Shield instance; a restarted one starts again from 1.
        states.clear()
'''),
    ('''        ).put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED))
''', '''        ).put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED))
        bindings.values.toSet().forEach { candidate.postMessage(JSONObject().put("command", "SNAPSHOT").put("tabId", it)) }
'''),
])])
