package com.voidhorizon.browser.engine

/** One Gecko pref from assets/gecko/engine-prefs.json. */
data class EnginePref(val name: String, val value: Any)

/**
 * Renders the GeckoView config file (prefs + optional env) that the runtime
 * reads through GeckoRuntimeSettings.configFilePath. Pure, so the exact text
 * is unit-tested. Pref names are validated; values are booleans, integers or
 * safely quoted strings only.
 */
object EngineConfig {
    private val PREF_NAME = Regex("^[A-Za-z0-9_.-]+$")
    private val ENV_NAME = Regex("^[A-Z][A-Z0-9_]*$")

    fun render(prefs: List<EnginePref>, env: Map<String, String> = emptyMap()): String = buildString {
        if (env.isNotEmpty()) {
            appendLine("env:")
            for ((k, v) in env) {
                require(ENV_NAME.matches(k)) { "bad env name: $k" }
                appendLine("  $k: ${quote(v)}")
            }
        }
        appendLine("prefs:")
        for (p in prefs) {
            require(PREF_NAME.matches(p.name)) { "bad pref name: ${p.name}" }
            appendLine("  ${p.name}: ${scalar(p.value)}")
        }
    }

    private fun scalar(value: Any): String = when (value) {
        is Boolean -> value.toString()
        is Int, is Long -> value.toString()
        is String -> quote(value)
        else -> throw IllegalArgumentException("unsupported pref value type: ${value::class.java.simpleName}")
    }

    /** YAML double-quoted scalar with backslash and quote escaping; control characters rejected. */
    private fun quote(s: String): String {
        require(s.none { it < ' ' }) { "control character in value" }
        return "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\""
    }
}
