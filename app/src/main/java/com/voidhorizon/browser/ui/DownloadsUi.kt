package com.voidhorizon.browser.ui

import android.text.format.Formatter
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
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.download.DownloadItem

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
                Text(stringResource(R.string.download_where), style = MaterialTheme.typography.bodySmall)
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
        DownloadItem.State.DONE -> stringResource(R.string.download_done, item.name)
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
