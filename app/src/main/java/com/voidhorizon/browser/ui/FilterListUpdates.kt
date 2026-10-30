package com.voidhorizon.browser.ui

import android.text.format.DateUtils
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.shield.CheckOutcome
import com.voidhorizon.browser.shield.FilterUpdater

/** Filter list source, last check, Check now and the automatic-updates switch (Shield panel). */
@Composable
fun FilterListUpdates(updates: FilterUpdater, enabled: Boolean) {
    val context = LocalContext.current
    val time = { at: Long ->
        DateUtils.formatDateTime(context, at,
            DateUtils.FORMAT_SHOW_DATE or DateUtils.FORMAT_ABBREV_MONTH or DateUtils.FORMAT_SHOW_TIME)
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        updates.lists?.let { lists ->
            val source = when {
                lists.source != "updated" -> stringResource(R.string.shield_lists_bundled)
                lists.channel == FilterUpdater.FIXTURE -> stringResource(R.string.shield_lists_updated_fixture, time(lists.appliedAt))
                else -> stringResource(R.string.shield_lists_updated, time(lists.appliedAt))
            }
            Text(source, modifier = Modifier.testTag("shield_lists_source"))
            lists.fallback?.let {
                Text(stringResource(if (it == "previous") R.string.shield_lists_fallback_previous else R.string.shield_lists_fallback_bundled),
                    color = MaterialTheme.colorScheme.error, modifier = Modifier.testTag("shield_lists_fallback"))
            }
        }
        updates.lastResult?.let { result ->
            val text = when (result.outcome) {
                CheckOutcome.UPDATED -> stringResource(R.string.shield_lists_result_updated, time(result.at))
                CheckOutcome.CURRENT -> stringResource(R.string.shield_lists_result_current, time(result.at))
                CheckOutcome.FAILED -> stringResource(R.string.shield_lists_result_failed, time(result.at), reasonText(result.reason))
            }
            Text(text, modifier = Modifier.testTag("shield_lists_result"))
        }
        TextButton(onClick = { updates.checkNow() }, enabled = enabled && !updates.checking,
            modifier = Modifier.testTag("shield_lists_check")) {
            Text(stringResource(if (updates.checking) R.string.shield_lists_checking else R.string.shield_lists_check))
        }
        updates.lists?.let { lists ->
            lists.previous?.let { previous ->
                // Name only the lists that would change (the uBO subset ships with the app).
                val changed = previous.lists.filter { p -> lists.lists.none { it.title == p.title && it.version == p.version } }
                val names = changed.ifEmpty { previous.lists }.joinToString(" · ") { "${it.title} ${it.version}" }
                TextButton(onClick = { updates.usePrevious() }, enabled = enabled && !updates.checking && !updates.reverting,
                    modifier = Modifier.testTag("shield_lists_previous")) {
                    Text(stringResource(if (updates.reverting) R.string.shield_lists_previous_running else R.string.shield_lists_previous))
                }
                Text(stringResource(R.string.shield_lists_previous_note, names, stringResource(
                    if (previous.source == "bundled") R.string.shield_lists_previous_bundled else R.string.shield_lists_previous_downloaded)),
                    style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag("shield_lists_previous_note"))
            }
        }
        updates.revertResult?.let { result ->
            Text(if (result.ok) stringResource(R.string.shield_lists_previous_done, time(result.at))
                else stringResource(R.string.shield_lists_previous_failed, reasonText(result.reason)),
                modifier = Modifier.testTag("shield_lists_previous_result"))
        }
        Row(verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.fillMaxWidth()
                .toggleable(value = updates.automatic, role = Role.Switch, onValueChange = { updates.changeAutomatic(it) })
                .testTag("shield_lists_automatic")) {
            Text(stringResource(R.string.shield_lists_automatic), modifier = Modifier.weight(1f))
            Switch(checked = updates.automatic, onCheckedChange = null)
        }
        Text(stringResource(R.string.shield_lists_disclosure), style = MaterialTheme.typography.bodySmall)
    }
}

@Composable
private fun reasonText(reason: String?): String {
    val r = reason.orEmpty()
    return when {
        r.startsWith("http-") -> stringResource(R.string.shield_reason_http, r.removePrefix("http-"))
        r == "network" -> stringResource(R.string.shield_reason_network)
        r == "timeout" || r == "no-answer" -> stringResource(R.string.shield_reason_timeout)
        r == "too-large" -> stringResource(R.string.shield_reason_too_large)
        r in setOf("not-utf8", "bad-header", "wrong-title") -> stringResource(R.string.shield_reason_invalid)
        r == "older" -> stringResource(R.string.shield_reason_older)
        r in setOf("too-few-rules", "too-many-rules", "canary", "parse", "engine-too-large") ->
            stringResource(R.string.shield_reason_checks)
        r == "save" -> stringResource(R.string.shield_reason_save)
        r == "busy" -> stringResource(R.string.shield_reason_busy)
        r == "unavailable" || r == "starting" -> stringResource(R.string.shield_reason_unavailable)
        r == "no-previous" -> stringResource(R.string.shield_reason_no_previous)
        else -> stringResource(R.string.shield_reason_internal)
    }
}
