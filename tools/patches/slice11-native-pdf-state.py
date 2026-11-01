"""Recognize the bundled viewer with native APIs and keep PDF status truthful."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('    val find = FindInPage { session.takeIf { open } }\n',
         '    val find = FindInPage { session.takeIf { open } }\n\n'
         '    /** Slice 11: native PDF.js recognition, cleared at every document/session boundary. */\n'
         '    val pdf = PdfDocumentState()\n'),
        ('        open = false\n', '        open = false\n        pdf.reset()\n'),
        ('    fun load(target: String) {\n        if (!open) return\n',
         '    fun load(target: String) {\n        if (!open) return\n        pdf.reset()\n'),
        ('    fun goBack() { httpWarning = false; permissions.navigate(""); session.goBack() }\n'
         '    fun goForward() { httpWarning = false; permissions.navigate(""); session.goForward() }\n',
         '    fun goBack() { pdf.reset(); httpWarning = false; permissions.navigate(""); session.goBack() }\n'
         '    fun goForward() { pdf.reset(); httpWarning = false; permissions.navigate(""); session.goForward() }\n'),
        ('    private fun recoverFromCrash() {\n        notice = null\n',
         '    private fun recoverFromCrash() {\n        pdf.reset()\n        notice = null\n'),
        ('    private var warningLocation: String? = null\n', '''    /** Native API only: PDF viewer scripts never receive an app messaging bridge. */
    private fun inspectPdf(source: GeckoSession) {
        if (!open || source !== session || loading || httpWarning || notice is TabNotice.LoadFailed) return
        val address = url
        if (!address.startsWith("https://") && !address.startsWith("http://")) return
        val token = pdf.token()
        source.isPdfJs().accept({ nativePdf ->
            if (open && source === session && url == address && !loading && !httpWarning &&
                notice !is TabNotice.LoadFailed) pdf.accept(token, nativePdf == true)
        }, { /* Recognition failure never disables browsing or creates a PDF claim. */ })
    }

    private var warningLocation: String? = null
'''),
        ('            loading = false\n            failedUrl = uri\n',
         '            pdf.reset()\n            loading = false\n            failedUrl = uri\n'),
        ('                permissions.navigate("") // No consent for an uncommitted target or a previous document.\n',
         '                pdf.reset()\n                permissions.navigate("") // No consent for an uncommitted target or a previous document.\n'),
        ('                if (success && !httpWarning && notice is TabNotice.LoadFailed) notice = null\n',
         '                if (success && !httpWarning && notice is TabNotice.LoadFailed) notice = null\n'
         '                if (success) inspectPdf(session)\n'),
        ('                if (title == HttpErrorPage.TITLE) return\n',
         '                if (title == HttpErrorPage.TITLE) return\n'
         '                inspectPdf(session)\n'),
        ('                notice = TabNotice.Crashed\n',
         '                pdf.reset()\n                notice = TabNotice.Crashed\n'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('                        ShieldStrip(engine, tab, toolsExpanded) { toolsExpanded = !toolsExpanded }\n',
         '                        ShieldStrip(engine, tab, toolsExpanded) { toolsExpanded = !toolsExpanded }\n'
         '                        if (tab.pdf.showing) PdfDocumentNotice()\n'),
        ('        status is ShieldStatus.Active -> when {\n',
         '        status is ShieldStatus.Active -> when {\n'
         '            tab.pdf.showing -> "Horizon Shield is ready · PDF viewer (contents not inspected)"\n'),
    ]),
])
