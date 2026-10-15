"""Wait for the replacement Activity composition to register its semantics root before assertions."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/AccessibilityLayoutTest.kt", [
    ('''        }
        compose.waitForIdle()
    }

    @Test fun bug042Address''',
     '''        }
        // setContent replaces an existing tree; idle alone can finish before the new root registers.
        compose.waitUntil(10_000) {
            runCatching { compose.onNodeWithTag("browser_chrome").fetchSemanticsNode() }.isSuccess
        }
        compose.waitForIdle()
    }

    @Test fun bug042Address'''),
])])
