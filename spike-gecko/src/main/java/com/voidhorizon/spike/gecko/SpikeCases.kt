package com.voidhorizon.spike.gecko

/**
 * Allow-listed fixture cases (mirrors :spike-webview SpikeRules; spikes stay
 * independent on purpose). Blocking rules live in assets/shield/background.js.
 */
object SpikeCases {
    const val FIRST_PARTY = "http://localhost:8711"

    private val CASES = mapOf(
        "index" to "/",
        "cold" to "/cold.html",
        "popup" to "/popup.html",
        "popup-auto" to "/popup-auto.html",
        "redirect" to "/redirect.html",
        "redirect-nav" to "/redirect-nav-auto.html",
        "ws" to "/ws.html",
        "media" to "/media.html",
        "sw" to "/sw.html",
    )

    /** When to start the first navigation relative to Shield start-up. */
    val GATES = setOf("none", "installed", "ready")

    fun casePath(case: String): String? = CASES[case]

    fun isValidRunId(run: String): Boolean =
        run.length in 1..40 && run.all { it in 'a'..'z' || it in 'A'..'Z' || it in '0'..'9' || it == '-' || it == '_' }

    fun fixtureUrl(path: String, run: String): String = "$FIRST_PARTY$path?run=$run"
}
