package com.voidhorizon.browser.prompts

import java.net.URI
import java.time.DayOfWeek
import java.time.Instant
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneOffset
import java.time.temporal.IsoFields
import java.time.temporal.TemporalAdjusters
import java.util.Locale

/**
 * Pure rules for page dialogs (BUG-078): page text shown as bounded plain text, the trusted
 * site label, and the exact value formats HTML date/time/colour inputs accept.
 */
object PromptValues {
    const val MAX_MESSAGE = 4_000
    const val MAX_LABEL = 300
    const val MAX_ANSWER = 10_000

    /** Page-supplied text: no controls except newline/tab, no bidi or zero-width format characters. */
    fun text(raw: String?, max: Int = MAX_MESSAGE): String {
        if (raw.isNullOrEmpty()) return ""
        val cleaned = buildString {
            for (ch in raw) {
                when {
                    ch == '\n' || ch == '\t' -> append(ch)
                    ch == '\r' -> Unit
                    ch.isISOControl() || Character.getType(ch) == Character.FORMAT.toInt() -> Unit
                    else -> append(ch)
                }
            }
        }.replace(Regex("\n{4,}"), "\n\n\n").trim()
        return if (cleaned.length <= max) cleaned else cleaned.take(max).trimEnd() + "…"
    }

    /** One-line page-supplied label (select options, group names). */
    fun label(raw: String?): String = text(raw?.replace('\n', ' ')?.replace('\t', ' '), MAX_LABEL)

    /**
     * The tab's committed site as `host[:port]`, never a path, query or credentials. Null for
     * anything that is not an ordinary web address; the dialog then says "this page".
     */
    fun site(url: String?): String? = runCatching {
        if (url.isNullOrEmpty() || url.length > 8192) return null
        val uri = URI(url)
        val scheme = uri.scheme?.lowercase(Locale.ROOT)
        if (scheme != "http" && scheme != "https") return null
        val host = uri.host?.lowercase(Locale.ROOT)?.takeIf { it.isNotEmpty() } ?: return null
        val port = uri.port.takeUnless { it == -1 || (scheme == "https" && it == 443) || (scheme == "http" && it == 80) }
        host + (port?.let { ":$it" } ?: "")
    }.getOrNull()

    /** True when a sign-in would travel unencrypted (loopback fixtures excepted). */
    fun insecure(url: String?): Boolean = runCatching {
        val uri = URI(url ?: return false)
        uri.scheme.equals("http", ignoreCase = true) &&
            uri.host?.lowercase(Locale.ROOT) !in setOf("localhost", "127.0.0.1", "[::1]")
    }.getOrDefault(false)

    enum class DateKind { DATE, MONTH, WEEK, TIME, DATETIME_LOCAL }

    /** GeckoView DateTimePrompt.Type constants (1..5). */
    fun dateKind(type: Int): DateKind? = when (type) {
        1 -> DateKind.DATE
        2 -> DateKind.MONTH
        3 -> DateKind.WEEK
        4 -> DateKind.TIME
        5 -> DateKind.DATETIME_LOCAL
        else -> null
    }

    fun hasDate(kind: DateKind) = kind != DateKind.TIME
    fun hasTime(kind: DateKind) = kind == DateKind.TIME || kind == DateKind.DATETIME_LOCAL

    /** The first day the value names (a month's 1st, an ISO week's Monday); null if unparsable. */
    fun parseDate(kind: DateKind, value: String?): LocalDate? = runCatching {
        val v = value?.trim().orEmpty()
        when (kind) {
            DateKind.DATE -> LocalDate.parse(v)
            DateKind.DATETIME_LOCAL -> LocalDate.parse(v.substringBefore('T'))
            DateKind.MONTH -> {
                val m = Regex("^(\\d{4,6})-(\\d{2})$").matchEntire(v) ?: return null
                LocalDate.of(m.groupValues[1].toInt(), m.groupValues[2].toInt(), 1)
            }
            DateKind.WEEK -> {
                val m = Regex("^(\\d{4,6})-W(\\d{2})$").matchEntire(v) ?: return null
                val week = m.groupValues[2].toInt()
                val base = LocalDate.of(m.groupValues[1].toInt(), 1, 4)
                if (week < 1 || week > base.range(IsoFields.WEEK_OF_WEEK_BASED_YEAR).maximum) return null
                base.with(IsoFields.WEEK_OF_WEEK_BASED_YEAR, week.toLong()).with(DayOfWeek.MONDAY)
            }
            DateKind.TIME -> null
        }
    }.getOrNull()

    /** The last day a max value still allows (end of that month or ISO week). */
    fun lastDay(kind: DateKind, value: String?): LocalDate? {
        val first = parseDate(kind, value) ?: return null
        return when (kind) {
            DateKind.MONTH -> first.with(TemporalAdjusters.lastDayOfMonth())
            DateKind.WEEK -> first.with(DayOfWeek.SUNDAY)
            else -> first
        }
    }

    fun parseTime(kind: DateKind, value: String?): LocalTime? = runCatching {
        val v = value?.trim().orEmpty()
        when (kind) {
            DateKind.TIME -> LocalTime.parse(v)
            DateKind.DATETIME_LOCAL -> if ('T' in v) LocalTime.parse(v.substringAfter('T')) else null
            else -> null
        }
    }.getOrNull()

    /** The exact string the input element accepts. */
    fun format(kind: DateKind, date: LocalDate?, time: LocalTime?): String? {
        fun hm(t: LocalTime) = String.format(Locale.ROOT, "%02d:%02d", t.hour, t.minute)
        return when (kind) {
            DateKind.DATE -> date?.toString()
            DateKind.MONTH -> date?.let { String.format(Locale.ROOT, "%04d-%02d", it.year, it.monthValue) }
            DateKind.WEEK -> date?.let {
                String.format(Locale.ROOT, "%04d-W%02d", it.get(IsoFields.WEEK_BASED_YEAR), it.get(IsoFields.WEEK_OF_WEEK_BASED_YEAR))
            }
            DateKind.TIME -> time?.let(::hm)
            DateKind.DATETIME_LOCAL -> if (date != null && time != null) "${date}T${hm(time)}" else null
        }
    }

    /** Material date pickers use UTC midnight milliseconds. */
    fun utcMillis(date: LocalDate): Long = date.atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli()
    fun dateOfUtcMillis(millis: Long): LocalDate = Instant.ofEpochMilli(millis).atZone(ZoneOffset.UTC).toLocalDate()

    /** `#rrggbb` lowercase, the only form an HTML colour input accepts; null otherwise. */
    fun color(value: String?): String? {
        val v = value?.trim()?.removePrefix("#")?.lowercase(Locale.ROOT) ?: return null
        return if (Regex("^[0-9a-f]{6}$").matches(v)) "#$v" else null
    }

    /** MIME types for the system picker from the input's accept list; anything odd → everything. */
    fun mimeTypes(raw: Array<String>?): Array<String> {
        val valid = raw.orEmpty().map { it.trim().lowercase(Locale.ROOT) }
            .filter { it.length <= 127 && Regex("^[a-z0-9.+-]+/[a-z0-9.+*-]+$").matches(it) }
            .distinct()
        return if (valid.isEmpty()) arrayOf("*/*") else valid.toTypedArray()
    }
}
