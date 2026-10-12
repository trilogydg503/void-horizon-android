"""Replace the page protection handle along with a recovered GeckoSession."""
from patch_support import apply

if __name__ == "__main__":
    apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('    val protection = engine.protection.bind(session)',
         '    var protection by mutableStateOf(engine.protection.bind(session))\n        private set'),
        ('        session = newSession().also { engine.protection.bind(it); it.open(engine.runtime) }',
         '        session = newSession().also { protection = engine.protection.bind(it); it.open(engine.runtime) }'),
    ])])
