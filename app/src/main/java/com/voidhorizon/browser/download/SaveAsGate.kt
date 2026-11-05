package com.voidhorizon.browser.download

/**
 * Slice 10b: the single "Ask where to save" choice that may be open. Pure (no Android types), so
 * its rules are JVM-tested: one choice at a time, the picker opens once per choice, a choice
 * older than the limit expires, and an answer for a choice that is gone (expired, dropped, or
 * never launched) belongs to nobody, so the caller deletes the document the picker created.
 * Times are a monotonic clock that keeps running in deep sleep (elapsedRealtime).
 */
class SaveAsGate<T : Any>(private val limitMs: () -> Long) {
    private class Open<T>(val value: T, val deadline: Long) {
        var launched = false
    }

    private var open: Open<T>? = null

    val current: T? get() = open?.value

    /** Starts a choice; false while another one is open. */
    fun start(value: T, now: Long): Boolean {
        if (open != null) return false
        open = Open(value, now + limitMs())
        return true
    }

    /** True once per choice: the picker may open for it now. */
    fun launch(): Boolean {
        val choice = open ?: return false
        if (choice.launched) return false
        choice.launched = true
        return true
    }

    /** The picker answered: the choice it belongs to, or null when that choice is gone. */
    fun answer(now: Long): T? {
        expire(now)
        val choice = open?.takeIf { it.launched } ?: return null
        open = null
        return choice.value
    }

    /** At or after its deadline the choice is dropped and returned; its body must be closed. */
    fun expire(now: Long): T? {
        val choice = open ?: return null
        if (now < choice.deadline) return null
        open = null
        return choice.value
    }

    /** Time left on the open choice, or null when none is open. */
    fun remainingMs(now: Long): Long? = open?.let { it.deadline - now }

    /** Drops the current choice when [which] matches it (the private session ended). */
    fun drop(which: (T) -> Boolean): T? {
        val choice = open?.takeIf { which(it.value) } ?: return null
        open = null
        return choice.value
    }
}

object SaveAsRules {
    /** Five minutes to pick a place. The page's response waits unread meanwhile, bounded by Gecko. */
    const val PICKER_LIMIT_MS = 5 * 60_000L

    /** The type the picker is given: the cleaned response type, or a neutral binary type. */
    fun pickerMime(mime: String?): String = mime ?: "application/octet-stream"

    /** The name to list after saving: the picked document's name, cleaned, or the offered one. */
    fun savedName(displayName: String?, offered: String): String =
        displayName?.takeIf { it.isNotBlank() }?.let { DownloadNames.sanitize(it) } ?: offered
}
