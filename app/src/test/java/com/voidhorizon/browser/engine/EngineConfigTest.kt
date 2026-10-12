package com.voidhorizon.browser.engine

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class EngineConfigTest {

    @Test
    fun rendersPrefsAndEnvAsYaml() {
        val yaml = EngineConfig.render(
            listOf(
                EnginePref("browser.safebrowsing.provider.google5.enabled", false),
                EnginePref("dom.security.https_only_mode", true),
                EnginePref("network.http.speculative-parallel-limit", 0),
                EnginePref("some.string.pref", "a \"quoted\" \\ value"),
            ),
            env = mapOf("MOZ_LOG" to "timestamp,sync,nsHostResolver:5"),
        )
        val expected = listOf(
            "env:",
            "  MOZ_LOG: \"timestamp,sync,nsHostResolver:5\"",
            "prefs:",
            "  browser.safebrowsing.provider.google5.enabled: false",
            "  dom.security.https_only_mode: true",
            "  network.http.speculative-parallel-limit: 0",
            "  some.string.pref: \"a \\\"quoted\\\" \\\\ value\"",
            "",
        ).joinToString("\n")
        assertEquals(expected, yaml)
    }

    @Test
    fun noEnvSectionWhenEmpty() {
        assertEquals("prefs:\n  a.b: true\n", EngineConfig.render(listOf(EnginePref("a.b", true))))
    }

    @Test
    fun rejectsInjectionAttempts() {
        assertThrows(IllegalArgumentException::class.java) {
            EngineConfig.render(listOf(EnginePref("a.b: true\n  evil.pref", true)))
        }
        assertThrows(IllegalArgumentException::class.java) {
            EngineConfig.render(listOf(EnginePref("a.b", "line\nbreak")))
        }
        assertThrows(IllegalArgumentException::class.java) {
            EngineConfig.render(listOf(EnginePref("a.b", 1.5)))
        }
        assertThrows(IllegalArgumentException::class.java) {
            EngineConfig.render(emptyList(), env = mapOf("bad name" to "x"))
        }
    }
}
