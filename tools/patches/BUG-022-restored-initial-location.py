"""Keep a restored tab's address through initial about:blank after its load is queued."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ("    private var restoreUrl: String? = null", "    private var restoreUrl: String? = null\n    private var restoringAddress: String? = null"),
    ("        restoreUrl = address.takeIf { it.isNotEmpty() }\n        url = address", "        restoreUrl = address.takeIf { it.isNotEmpty() }\n        restoringAddress = restoreUrl\n        url = address"),
    ("        restoreUrl = null\n        started = true", "        restoreUrl = null\n        if (restoringAddress != target) restoringAddress = null\n        started = true"),
    ("""                // BUG-002: a fresh session reports about:blank; show it as no address.
                this@BrowserTab.url = if (url == "about:blank") "" else url
                // An unopened restored background session can report its initial about:blank.
                if (restoreUrl != null && url == "about:blank") {
                    this@BrowserTab.url = restoreUrl!!
                    return
                }
                committedUrl = this@BrowserTab.url""", """                // BUG-022: initial about:blank can arrive after the selected restore is queued.
                // It does not replace either a selected or background tab's saved address.
                if (restoringAddress != null && url == "about:blank") return
                this@BrowserTab.url = if (url == "about:blank") "" else url
                restoringAddress = null
                committedUrl = this@BrowserTab.url"""),
    ("            if (session === this@BrowserTab.session && restoreUrl == null) {\n                this@BrowserTab.title", "            if (session === this@BrowserTab.session &&\n                !(restoringAddress != null && title.isNullOrEmpty())) {\n                this@BrowserTab.title"),
])])
