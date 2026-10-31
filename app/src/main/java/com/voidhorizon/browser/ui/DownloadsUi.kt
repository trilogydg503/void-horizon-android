package com.voidhorizon.browser.ui

import android.content.ActivityNotFoundException
import android.text.format.Formatter
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.download.SaveAsDocument

/** Every file a page offers is confirmed here first; names and sites are shown as plain text. */
@Composable
fun DownloadPrompt(downloads: DownloadController) {
    val offer = downloads.pending ?: return
    val context = LocalContext.current
    val size = offer.size?.let { Formatter.formatShortFileSize(context, it) } ?: stringResource(R.string.download_size_unknown)
    AlertDialog(
        onDismissRequest = downloads::decline,
        title = { Text(stringResource(R.string.download_title)) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(offer.name, style = MaterialTheme.typography.titleMedium, modifier = Modifier.testTag("download_name"))
                Text(stringResource(R.string.download_details, size, offer.host.ifEmpty { "—" }))
                if (offer.risky) {
                    Text(
                        stringResource(R.string.download_risky),
                        color = MaterialTheme.colorScheme.error,
                        modifier = Modifier.testTag("download_risky"),
                    )
                }
                Text(stringResource(if (downloads.settings.askWhere) R.string.download_where_ask else R.string.download_where),
                    style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag("download_where"))
            }
        },
        confirmButton = {
            TextButton(onClick = downloads::accept, modifier = Modifier.testTag("download_accept")) {
                Text(stringResource(R.string.download_accept))
            }
        },
        dismissButton = {
            TextButton(onClick = downloads::decline, modifier = Modifier.testTag("download_decline")) {
                Text(stringResource(R.string.download_decline))
            }
        },
    )
}

/**
 * Slice 10b: opens Android's save-as picker once for an accepted download while "Ask where to
 * save each file" is on. The choice lives in [DownloadController], so a configuration change
 * neither loses nor repeats it; the registered launcher delivers the answer after recreation.
 */
@Composable
fun DownloadSaveAsPicker(downloads: DownloadController) {
    val launcher = rememberLauncherForActivityResult(SaveAsDocument()) { uri -> downloads.chosen(uri) }
    val choice = downloads.choosing
    LaunchedEffect(choice) {
        if (choice != null && downloads.startChoosing()) {
            try {
                launcher.launch(SaveAsDocument.Request(choice.name, choice.mime))
            } catch (_: ActivityNotFoundException) {
                downloads.chosen(null)
            }
        }
    }
}

/**
 * The most recent download of the selected tab's mode: progress with Cancel, or its outcome
 * with Dismiss. BUG-047: private download names never show in normal tabs.
 */
@Composable
fun DownloadStatus(downloads: DownloadController, privateMode: Boolean) {
    val item = downloads.items.firstOrNull { it.isPrivate == privateMode } ?: return
    val context = LocalContext.current
    val received = Formatter.formatShortFileSize(context, item.received)
    val message = when (item.state) {
        DownloadItem.State.RUNNING -> stringResource(R.string.download_running, item.name, received)
        DownloadItem.State.DONE -> stringResource(if (item.chosenPlace) R.string.download_done_chosen else R.string.download_done, item.name)
        DownloadItem.State.FAILED -> stringResource(R.string.download_failed, item.name)
        DownloadItem.State.CANCELLED -> stringResource(R.string.download_cancelled, item.name)
    }
    Surface(
        color = MaterialTheme.colorScheme.surfaceVariant,
        modifier = Modifier.fillMaxWidth().padding(8.dp).testTag("download_status"),
    ) {
        Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(message, maxLines = 2, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyMedium)
            if (item.state == DownloadItem.State.RUNNING) {
                val total = item.size
                if (total != null && total > 0) {
                    LinearProgressIndicator(progress = { (item.received.toFloat() / total).coerceIn(0f, 1f) }, modifier = Modifier.fillMaxWidth())
                } else {
                    LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (item.state == DownloadItem.State.RUNNING) {
                    TextButton(onClick = { downloads.cancel(item) }, modifier = Modifier.testTag("download_cancel")) {
                        Text(stringResource(R.string.download_cancel))
                    }
                } else {
                    TextButton(onClick = { downloads.dismiss(item) }, modifier = Modifier.testTag("download_dismiss")) {
                        Text(stringResource(R.string.notice_dismiss))
                    }
                }
            }
        }
    }
}
