"""BUG-055: preserve a queued address when a new session reports its initial about:blank."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ('''                // BUG-022: initial about:blank can arrive after the selected restore is queued.
                // It does not replace either a selected or background tab's saved address.
                if (restoringAddress != null && url == "about:blank") return
''', '''                // BUG-022/055: initial about:blank can arrive after restore or a submitted
                // navigation is queued. Preserve the address waiting for startup checks.
                if ((restoringAddress != null || pendingUrl != null) && url == "about:blank") return
'''),
])])
