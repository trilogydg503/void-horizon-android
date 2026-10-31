package com.voidhorizon.browser.shield

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONObject

/** One Shield decision as Shield reported it; the target is already reduced to a site or a label. */
data class InspectedRequest(val time: Long, val action: String, val type: String, val target: String, val party: String)

/** Newest first, at most [MAX]; plain Kotlin so the cap and validation are JVM-tested. */
class InspectorBuffer {
    private val items = ArrayDeque<InspectedRequest>()
    var discarded = 0
        private set
    val entries: List<InspectedRequest> get() = items.toList()

    fun add(request: InspectedRequest) {
        items.addFirst(request)
        if (items.size > MAX) {
            items.removeLast()
            discarded++
        }
    }

    fun clear() {
        items.clear()
        discarded = 0
    }

    companion object {
        const val MAX = 200
        val ACTIONS = setOf("blocked", "replaced", "allowed", "off", "transport-upgraded", "transport-blocked", "unavailable")
        val TYPES = setOf("main_frame", "sub_frame", "stylesheet", "script", "image", "imageset", "font", "object",
            "object_subrequest", "xmlhttprequest", "ping", "beacon", "csp_report", "media", "websocket", "web_manifest",
            "speculative", "xslt", "other")
        private val PARTIES = setOf("first", "third", "unknown")
        private val SITE = Regex("(https?|wss?)://[a-z0-9.-]{1,253}")
        private val LABEL = Regex("(https?|wss?) · (IP address|local name|separate network|unlisted site)")
        private val OTHER = setOf("data", "blob", "other scheme", "unreadable address")

        /** Anything outside Shield's closed vocabulary is dropped, never shown. */
        fun parse(time: Long, action: String, type: String, target: String, party: String): InspectedRequest? =
            if (time > 0 && action in ACTIONS && type in TYPES && party in PARTIES &&
                (SITE.matches(target) || LABEL.matches(target) || target in OTHER)
            ) InspectedRequest(time, action, type, target, party) else null
    }
}

/**
 * Slice 8: opt-in, in-memory request inspector for one tab. Shield reports decisions only
 * while this is open for that tab; closing, a tab change or a Shield disconnect clears it.
 * Nothing is written to disk or logged.
 */
class RequestInspector(private val send: (JSONObject) -> Boolean) {
    private val buffer = InspectorBuffer()

    var tabId: Int? by mutableStateOf(null)
        private set
    var paused: Boolean by mutableStateOf(false)
        private set
    var entries: List<InspectedRequest> by mutableStateOf(emptyList())
        private set
    var discarded: Int by mutableIntStateOf(0)
        private set

    fun open(tabId: Int): Boolean {
        close()
        if (!command(tabId, true)) return false
        this.tabId = tabId
        return true
    }

    fun close() {
        tabId?.let { command(it, false) }
        reset()
    }

    /** Paused: Shield stops reporting; it keeps protecting the tab as before. */
    fun pause(value: Boolean) {
        val id = tabId ?: return
        if (command(id, !value)) paused = value
    }

    fun clear() {
        buffer.clear()
        publish()
    }

    /** Shield's port is gone, and with it the background's inspection. */
    fun reset() {
        tabId = null
        paused = false
        buffer.clear()
        publish()
    }

    fun onEvent(json: JSONObject) {
        val id = tabId ?: return
        if (paused || json.optInt("tabId", -1) != id) return
        val request = InspectorBuffer.parse(json.optLong("t"), json.optString("action"), json.optString("type"),
            json.optString("target"), json.optString("party")) ?: return
        buffer.add(request)
        publish()
    }

    private fun publish() {
        entries = buffer.entries
        discarded = buffer.discarded
    }

    private fun command(id: Int, on: Boolean) = send(JSONObject().put("command", "INSPECT").put("tabId", id).put("on", on))
}
