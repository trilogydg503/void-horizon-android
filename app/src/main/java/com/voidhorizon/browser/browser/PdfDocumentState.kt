package com.voidhorizon.browser.browser

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/** Native viewer recognition only; never infer PDF from a URL suffix or page-provided title. */
class PdfDocumentState {
    private var generation = 0
    private var probes = 0
    var showing by mutableStateOf(false)
        private set

    fun token(): Int = generation

    /** At most four event-driven checks per document; no timer or permanent polling. */
    fun beginProbe(): Int? = if (showing || probes >= 4) null else generation.also { probes++ }

    fun reset() {
        generation++
        probes = 0
        showing = false
    }

    /** A late false result cannot erase a successful recognition in the same document. */
    fun accept(token: Int, nativePdf: Boolean) {
        if (token == generation && nativePdf) showing = true
    }
}
