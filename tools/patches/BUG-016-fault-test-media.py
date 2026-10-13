"""BUG-016 follow-up: the isolated Shield fault test builds its own BrowserTab,
which now takes the MediaPlayback bridge (see BUG-016-background-media.py)."""
from patch_support import apply

FAULT_TEST = "app/src/androidTest/java/com/voidhorizon/browser/ShieldStartupFailureTest.kt"

if __name__ == "__main__":
    apply([
        (FAULT_TEST, [
            ("import com.voidhorizon.browser.engine.ShieldStatus\n",
             "import com.voidhorizon.browser.engine.ShieldStatus\nimport com.voidhorizon.browser.media.MediaPlayback\n"),
            ("                tab = BrowserTab(engine, SearchSettings(context))\n",
             "                tab = BrowserTab(engine, SearchSettings(context), MediaPlayback(context))\n"),
        ]),
    ])
