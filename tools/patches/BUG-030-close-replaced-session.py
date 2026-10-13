"""Release the previous engine context before recovering a tab's session."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ("        engine.protection.unbind(session)\n        session = newSession()",
     "        engine.protection.unbind(session)\n        session.close() // BUG-030: no retained engine/private context after replacement.\n        session = newSession()"),
])])
