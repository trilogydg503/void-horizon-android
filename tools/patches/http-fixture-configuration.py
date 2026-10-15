"""Bounded debug-only instrumentation DNS override and exact fixture-history cleanup."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ('        private fun writeConfig(context: Context): String {',
         '        /** Set by the test run listener before runtime creation; never enabled by production UI. */\n        @Volatile var httpFixturesForTesting = false\n\n        private fun writeConfig(context: Context): String {'),
        ('            file.writeText(EngineConfig.render(EnginePrefsAsset.load(context), emptyMap()))',
         '            val prefs = EnginePrefsAsset.load(context).toMutableList()\n            if (httpFixturesForTesting && context.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0) {\n                prefs += EnginePref("network.dns.localDomains", "one.vh-http.invalid,two.vh-http.invalid,stale.vh-http.invalid,restart.vh-http.invalid,slow.vh-http.invalid")\n            }\n            file.writeText(EngineConfig.render(prefs, emptyMap()))'),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt", [
        ('        FilterUpdater.automaticSuspended = true',
         '        FilterUpdater.automaticSuspended = true\n        com.voidhorizon.browser.engine.BrowserEngine.httpFixturesForTesting =\n            InstrumentationRegistry.getArguments().getString("vhHttpFixtures") == "true"'),
        ('private val fixtureHosts = setOf("localhost", "127.0.0.1", "a.example.com")',
         'private val fixtureHosts = setOf("localhost", "127.0.0.1", "a.example.com",\n            "one.vh-http.invalid", "two.vh-http.invalid", "stale.vh-http.invalid",\n            "restart.vh-http.invalid", "slow.vh-http.invalid")'),
    ]),
])
