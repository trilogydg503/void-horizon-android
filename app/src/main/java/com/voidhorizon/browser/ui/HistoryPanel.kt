package com.voidhorizon.browser.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.profile.HistoryEntry
import com.voidhorizon.browser.profile.HistoryStore
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle

/**
 * History: newest first, grouped by day; search, open, open in a new tab, delete one
 * entry, clear all (confirmed). Titles and addresses are plain single-line text.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HistoryPanel(store: HistoryStore, tabs: TabManager?, dismiss: () -> Unit) {
    var filter by remember { mutableStateOf("") }
    var confirmClear by remember { mutableStateOf(false) }
    if (confirmClear) {
        ClearDialog(store.entries.size, onClear = {
            store.clear()
            confirmClear = false
        }, onCancel = { confirmClear = false })
    }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        // The sheet has its own window and focus owner: the search field's focus lives here.
        val focus = LocalFocusManager.current
        Column(modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    stringResource(R.string.history_title, store.entries.size),
                    style = MaterialTheme.typography.headlineSmall,
                    modifier = Modifier.weight(1f).semantics { heading() },
                )
                TextButton(
                    onClick = {
                        // BUG-027: the keyboard must not slide back up after the dialog closes.
                        focus.clearFocus()
                        confirmClear = true
                    },
                    enabled = store.entries.isNotEmpty() && !store.readOnly,
                    modifier = Modifier.testTag("history_clear"),
                ) { Text(stringResource(R.string.history_clear)) }
            }
            store.problem?.let { problem ->
                Text(
                    stringResource(
                        when (problem) {
                            HistoryStore.Problem.UNREADABLE_KEPT -> R.string.history_problem_unreadable
                            HistoryStore.Problem.RECOVERY_FAILED -> R.string.history_problem_recovery
                            HistoryStore.Problem.NEWER_VERSION -> R.string.history_problem_newer
                            HistoryStore.Problem.WRITE_FAILED -> R.string.history_problem_write
                        },
                    ),
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.bodySmall,
                )
            }
            if (store.entries.isEmpty()) {
                Text(
                    stringResource(R.string.history_empty),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(bottom = 24.dp),
                )
            } else {
                OutlinedTextField(
                    value = filter,
                    onValueChange = { filter = it },
                    singleLine = true,
                    placeholder = { Text(stringResource(R.string.history_filter)) },
                    modifier = Modifier.fillMaxWidth().testTag("history_filter"),
                )
            }
            val query = filter.trim()
            val shown = store.entries.filter {
                query.isEmpty() || it.title.contains(query, ignoreCase = true) || it.url.contains(query, ignoreCase = true)
            }
            val zone = ZoneId.systemDefault()
            val today = LocalDate.now(zone)
            val days = shown.withIndex().groupBy { Instant.ofEpochMilli(it.value.lastVisited).atZone(zone).toLocalDate() }
            LazyColumn(modifier = Modifier.fillMaxWidth().padding(bottom = 24.dp)) {
                days.forEach { (day, rows) ->
                    item(key = "day-${day.toEpochDay()}") { DayHeader(day, today) }
                    rows.forEach { (index, entry) ->
                        item(key = entry.id) {
                            HistoryRow(
                                index, entry, zone, canOpenNew = tabs?.canOpen == true,
                                onOpen = {
                                    tabs?.selected?.submit(entry.url)
                                    dismiss()
                                },
                                onOpenNew = {
                                    tabs?.let { it.newTab(privateMode = it.selected.isPrivate) }?.submit(entry.url)
                                    dismiss()
                                },
                                onDelete = { store.remove(entry.id) },
                                deletable = !store.readOnly,
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun DayHeader(day: LocalDate, today: LocalDate) {
    val label = when (day) {
        today -> stringResource(R.string.history_today)
        today.minusDays(1) -> stringResource(R.string.history_yesterday)
        else -> day.format(DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM))
    }
    Text(
        label,
        style = MaterialTheme.typography.titleSmall,
        color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.padding(top = 12.dp, bottom = 4.dp).semantics { heading() },
    )
}

@Composable
private fun HistoryRow(
    index: Int,
    entry: HistoryEntry,
    zone: ZoneId,
    canOpenNew: Boolean,
    onOpen: () -> Unit,
    onOpenNew: () -> Unit,
    onDelete: () -> Unit,
    deletable: Boolean,
) {
    val name = entry.title.ifEmpty { entry.url }
    val time = Instant.ofEpochMilli(entry.lastVisited).atZone(zone).toLocalTime()
        .format(DateTimeFormatter.ofLocalizedTime(FormatStyle.SHORT))
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth().clickable(onClick = onOpen).padding(start = 4.dp, top = 4.dp, bottom = 4.dp)
            .testTag("history_row_$index"),
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(name, maxLines = 1, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyLarge)
            Text(
                "$time · ${entry.url}", maxLines = 1, overflow = TextOverflow.Ellipsis,
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        RowButton("⧉", stringResource(R.string.history_open_new, name), "history_new_$index", canOpenNew, onOpenNew)
        RowButton("✕", stringResource(R.string.history_delete, name), "history_delete_$index", deletable, onDelete)
    }
}

@Composable
private fun RowButton(glyph: String, label: String, tag: String, enabled: Boolean, onClick: () -> Unit) {
    TextButton(
        onClick = onClick,
        enabled = enabled,
        modifier = Modifier.size(48.dp).semantics { contentDescription = label }.testTag(tag),
    ) { Text(glyph, style = MaterialTheme.typography.titleMedium) }
}

@Composable
private fun ClearDialog(count: Int, onClear: () -> Unit, onCancel: () -> Unit) {
    AlertDialog(
        onDismissRequest = onCancel,
        title = { Text(stringResource(R.string.history_clear_title)) },
        text = { Text(pluralStringResource(R.plurals.history_clear_text, count, count)) },
        confirmButton = {
            TextButton(onClick = onClear, modifier = Modifier.testTag("history_clear_confirm")) {
                Text(stringResource(R.string.history_clear))
            }
        },
        dismissButton = {
            TextButton(onClick = onCancel, modifier = Modifier.testTag("history_clear_cancel")) {
                Text(stringResource(R.string.bookmark_cancel))
            }
        },
    )
}
