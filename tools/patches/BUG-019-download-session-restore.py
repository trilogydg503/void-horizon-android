"""A fresh-tab download is never a saved page, so restart cannot offer it again."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ("                if (committedUrl.isEmpty()) started = false", "                if (committedUrl.isEmpty()) started = false\n                lastRequestedUrl = committedUrl.takeIf { it.isNotEmpty() }\n                pendingUrl = null\n                onChanged()"),
])])
