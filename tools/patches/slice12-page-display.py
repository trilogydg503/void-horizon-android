"""Wire native page text/zoom settings before first navigation and expose trusted controls."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ('    val cookies: CookiePolicy,\n', '    val cookies: CookiePolicy,\n    val pageDisplay: PageDisplaySettings,\n'),
        ('            val cookies = CookiePolicy(app)\n            val settings = GeckoRuntimeSettings.Builder()\n',
         '            val cookies = CookiePolicy(app)\n            val pageDisplay = PageDisplaySettings(app)\n'
         '            val settings = pageDisplay.applyTo(GeckoRuntimeSettings.Builder())\n'),
        ('            cookies.attach(runtime.settings.contentBlocking)\n'
         '            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting, cookies).also {\n',
         '            cookies.attach(runtime.settings.contentBlocking)\n            pageDisplay.attach(runtime.settings)\n'
         '            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting, cookies, pageDisplay).also {\n'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('                                SearchOptions(tab.searchSettings)\n',
         '                                SearchOptions(tab.searchSettings)\n                                PageDisplayButton(engine.pageDisplay)\n'),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('</resources>', '''    <string name="page_display_title">Page text &amp; zoom</string>
    <string name="page_display_note">For web pages in all normal and private tabs. Reload an open page yourself if needed. Browser controls still follow Android.</string>
    <string name="page_text_system">Follow Android font size</string>
    <string name="page_text_percent">%1$d%%</string>
    <string name="page_force_zoom">Allow zoom on pages that disable it</string>
    <string name="page_force_zoom_note">Allows pinch zoom despite page restrictions. Does not reload the page.</string>
    <string name="page_display_done">Done</string>
    <string name="page_display_reset">Reset</string>
</resources>'''),
    ]),
])
