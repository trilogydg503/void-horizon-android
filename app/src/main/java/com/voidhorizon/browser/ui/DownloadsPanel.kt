package com.voidhorizon.browser.ui

import android.os.Build
import android.text.format.DateFormat
import android.text.format.Formatter
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.Switch
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.download.DownloadNames
import com.voidhorizon.browser.download.SavedDownload
import java.util.Date

@Composable
fun DownloadsButton(downloads: DownloadController) {
    var open by remember { mutableStateOf(false) }
    val keyboard = LocalSoftwareKeyboardController.current
    val focus = LocalFocusManager.current
    if (open) DownloadsPanel(downloads) { open = false }
    TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); open = true },
        modifier = Modifier.testTag("downloads_open")) { Text(stringResource(R.string.downloads_open)) }
}

/** Plain-text metadata only. File actions always originate in a tap, never from a page. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DownloadsPanel(downloads: DownloadController, dismiss: () -> Unit) {
    var deleting by remember { mutableStateOf<SavedDownload?>(null) }
    val context = LocalContext.current
    deleting?.let { record ->
        AlertDialog(onDismissRequest = { deleting = null },
            title = { Text(stringResource(R.string.downloads_delete_title)) },
            text = { Text(stringResource(R.string.downloads_delete_message, record.name)) },
            confirmButton = {
                TextButton(onClick = { downloads.deleteFile(record); deleting = null },
                    modifier = Modifier.testTag("downloads_delete_confirm")) { Text(stringResource(R.string.downloads_delete)) }
            },
            dismissButton = {
                TextButton(onClick = { deleting = null }, modifier = Modifier.testTag("downloads_delete_cancel")) {
                    Text(stringResource(R.string.downloads_cancel_dialog))
                }
            })
    }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row {
                Text(stringResource(R.string.downloads_open), style = MaterialTheme.typography.headlineSmall,
                    modifier = Modifier.weight(1f).semantics { heading() })
                TextButton(onClick = dismiss, modifier = Modifier.testTag("downloads_close")) {
                    Text(stringResource(R.string.downloads_close))
                }
            }
            Text(stringResource(R.string.downloads_disclosure), style = MaterialTheme.typography.bodySmall)
            // Slice 10b: Ask where to save each file (off by default).
            val askWhere = downloads.settings.askWhere
            Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()
                .toggleable(askWhere, role = Role.Switch, onValueChange = downloads.settings::enableAskWhere)
                .testTag("downloads_ask_where")) {
                Column(Modifier.weight(1f)) {
                    Text(stringResource(R.string.downloads_ask_where))
                    Text(stringResource(if (askWhere) R.string.downloads_ask_where_on else R.string.downloads_ask_where_off),
                        style = MaterialTheme.typography.bodySmall)
                }
                Switch(askWhere, onCheckedChange = null)
            }
            if (Build.VERSION.SDK_INT < 29) Text(stringResource(R.string.downloads_old_android))
            if (downloads.ledger.problem) Text(stringResource(R.string.downloads_journal_problem), color = MaterialTheme.colorScheme.error)
            if (downloads.actionProblem) {
                Text(stringResource(R.string.downloads_action_problem), color = MaterialTheme.colorScheme.error,
                    modifier = Modifier.testTag("downloads_problem"))
                TextButton(onClick = downloads::dismissActionProblem) { Text(stringResource(R.string.notice_dismiss)) }
            }
            // BUG-040: LazyColumn measures later. Do not mix a captured running list with live records.
            val completed = downloads.ledger.records.toList()
            val running = downloads.items.filter { !it.isPrivate && it.state == DownloadItem.State.RUNNING }
            if (running.isEmpty() && completed.isEmpty()) Text(stringResource(R.string.downloads_empty))
            LazyColumn(Modifier.fillMaxWidth().weight(1f, fill = false).padding(bottom = 24.dp)) {
                items(running, key = { "active/${it.id}" }) { item ->
                    Column(Modifier.padding(vertical = 8.dp).testTag("downloads_running_${item.id}")) {
                        Text(item.name, style = MaterialTheme.typography.titleMedium)
                        Text(stringResource(R.string.downloads_active) + " · " + Formatter.formatShortFileSize(context, item.received))
                        TextButton(onClick = { downloads.cancel(item) }, modifier = Modifier.testTag("downloads_cancel_${item.id}")) {
                            Text(stringResource(R.string.download_cancel))
                        }
                    }
                }
                items(completed, key = { "saved/${it.id}" }) { record ->
                    Column(Modifier.fillMaxWidth().padding(vertical = 8.dp).testTag("downloads_row_${record.id}")) {
                        Text(record.name, style = MaterialTheme.typography.titleMedium)
                        val state = stringResource(when (record.outcome) {
                            "DONE" -> R.string.downloads_saved
                            "CANCELLED" -> R.string.downloads_cancelled
                            else -> R.string.downloads_failed
                        })
                        val date = Date(record.time)
                        Text("$state · ${Formatter.formatShortFileSize(context, record.bytes)} · " +
                            DateFormat.getDateFormat(context).format(date) + " " + DateFormat.getTimeFormat(context).format(date),
                            style = MaterialTheme.typography.bodySmall)
                        val risky = record.risky || DownloadNames.risky(record.name, null)
                        if (risky) Text(stringResource(R.string.downloads_risky_no_open), style = MaterialTheme.typography.bodySmall)
                        if (record.fileId == null && record.outcome == "DONE" && Build.VERSION.SDK_INT >= 29) {
                            Text(stringResource(R.string.downloads_saved_elsewhere), style = MaterialTheme.typography.bodySmall)
                        }
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            if (record.fileId != null && !risky) {
                                TextButton(onClick = { downloads.open(record) { context.startActivity(it) } },
                                    modifier = Modifier.testTag("downloads_view_${record.id}")) { Text(stringResource(R.string.downloads_view_file)) }
                            }
                            TextButton(onClick = { downloads.removeRecord(record) }, enabled = !downloads.ledger.readOnly,
                                modifier = Modifier.testTag("downloads_remove_${record.id}")) { Text(stringResource(R.string.downloads_remove)) }
                            if (record.fileId != null) {
                                TextButton(onClick = { deleting = record }, enabled = !downloads.ledger.readOnly,
                                    modifier = Modifier.testTag("downloads_delete_${record.id}")) { Text(stringResource(R.string.downloads_delete)) }
                            }
                        }
                    }
                }
            }
        }
    }
}
