"""Slice 9: third-party cookies. Gecko's cookie isolation stays the default, set explicitly;
a Shield-panel switch blocks all third-party cookies for normal and private tabs (owner
decisions 2026-10-30). Adds the cookie fixture routes and the phone-suite audit."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ('''    private val connectControls: Boolean,
) {
''', '''    private val connectControls: Boolean,
    /** Third-party cookie choice (Slice 9); applied to this runtime's content-blocking settings. */
    val cookies: CookiePolicy,
) {
'''),
        ('''            val settings = GeckoRuntimeSettings.Builder()
                .configFilePath(writeConfig(app))
                .remoteDebuggingEnabled(false)
                .consoleOutput(false)
                .contentBlocking(
                    ContentBlocking.Settings.Builder()
                        .safeBrowsing(ContentBlocking.SafeBrowsing.NONE)
                        .build(),
                )
                .build()
            val runtime = GeckoRuntime.create(app, settings)
            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting).also {
''', '''            val cookies = CookiePolicy(app)
            val settings = GeckoRuntimeSettings.Builder()
                .configFilePath(writeConfig(app))
                .remoteDebuggingEnabled(false)
                .consoleOutput(false)
                .contentBlocking(
                    cookies.applyTo(
                        ContentBlocking.Settings.Builder()
                            .safeBrowsing(ContentBlocking.SafeBrowsing.NONE),
                    ).build(),
                )
                .build()
            val runtime = GeckoRuntime.create(app, settings)
            cookies.attach(runtime.settings.contentBlocking)
            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting, cookies).also {
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/ShieldPanel.kt", [
        ('''            Text(stringResource(R.string.shield_count_note), style = MaterialTheme.typography.bodySmall)
''', '''            ThirdPartyCookies(engine.cookies)
            Text(stringResource(R.string.shield_count_note), style = MaterialTheme.typography.bodySmall)
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''</resources>''', '''    <string name="cookies_title">Third-party cookies</string>
    <string name="cookies_block_title">Block all third-party cookies</string>
    <string name="cookies_state_isolated">Off: content embedded from other sites gets a separate cookie jar for each site you visit (Gecko’s cookie isolation), so its cookies can’t follow you from site to site.</string>
    <string name="cookies_state_blocked">On: content embedded from other sites gets no cookies and no site storage.</string>
    <string name="cookies_note">Applies to normal and private tabs, for pages loaded after the change; use Reload for this page. Blocking can break embedded sign-in buttons, comments, captchas and some payment checks. Sites you open directly keep their own cookies. Shield’s Off for this site does not change this setting.</string>
</resources>'''),
    ]),
    ("tools/fixtures/shield_fixture_server.py", [
        ('''from private_fixtures import private_response
''', '''from private_fixtures import private_response
from cookie_fixtures import FRAME as COOKIE_FRAME, frame_response as cookie_frame, observed as cookie_observed, \\
    top_response as cookie_top
'''),
        ('''        line = json.dumps(entry, sort_keys=True)
''', '''        if urlsplit(self.path).path == COOKIE_FRAME:
            # Only the run's synthetic cookie, as empty/1/unexpected; never other Cookie content.
            entry["tp_cookie"] = cookie_observed(self.headers.get("Cookie", ""), parse_qs(urlsplit(self.path).query))
        line = json.dumps(entry, sort_keys=True)
'''),
        ('''            if private is not None:
                return self.send(*private)
''', '''            if private is not None:
                return self.send(*private)
            top = cookie_top(p, query, run, THIRD)
            if top is not None:
                return self.send(*top)
'''),
        ('''        # Third-party server.
''', '''        # Third-party server.
        cookie = cookie_frame(p, query, run)
        if cookie is not None:
            return self.send(*cookie)
'''),
    ]),
    ("tools/release/run_phone_suite.py", [
        ("'address_suggestions','bookmark_import')", "'address_suggestions','bookmark_import','third_party_cookies')"),
    ]),
])
