package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.shield.InspectedRequest
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

private val TIME = DateTimeFormatter.ofPattern("HH:mm:ss")

/**
 * Opens the inspection for [tab] and ends it when dismissed, when the selected tab changes or
 * Shield disconnects. One scrolling list, so the rows keep their room in landscape.
 */
@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun RequestInspectorSheet(engine: BrowserEngine, tab: BrowserTab, dismiss: () -> Unit) {
    val controller = engine.protection
    val inspector = controller.inspector
    val inspected = remember { tab }
    DisposableEffect(Unit) {
        val id = inspected.protection.state?.tabId
        if (id == null || !inspector.open(id)) dismiss()
        onDispose { inspector.close() }
    }
    LaunchedEffect(tab, controller.connected) {
        if (tab !== inspected || !controller.connected) dismiss()
    }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        LazyColumn(Modifier.fillMaxWidth().testTag("inspector_sheet"),
            contentPadding = PaddingValues(start = 20.dp, end = 20.dp, bottom = 20.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)) {
            item { Text(stringResource(R.string.inspector_title), style = MaterialTheme.typography.headlineSmall) }
            item { Text(stringResource(R.string.inspector_note), style = MaterialTheme.typography.bodySmall) }
            item {
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    TextButton(onClick = { inspector.pause(!inspector.paused) }, modifier = Modifier.testTag("inspector_pause")) {
                        Text(stringResource(if (inspector.paused) R.string.inspector_resume else R.string.inspector_pause))
                    }
                    TextButton(onClick = inspector::clear, modifier = Modifier.testTag("inspector_clear")) {
                        Text(stringResource(R.string.inspector_clear))
                    }
                    TextButton(onClick = { inspected.reload() }, modifier = Modifier.testTag("inspector_reload")) {
                        Text(stringResource(R.string.inspector_reload))
                    }
                    TextButton(onClick = dismiss, modifier = Modifier.testTag("inspector_close")) {
                        Text(stringResource(R.string.inspector_close))
                    }
                }
            }
            item {
                Text(stringResource(R.string.inspector_counts, inspector.entries.size, inspector.discarded),
                    style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag("inspector_counts"))
            }
            if (inspector.paused) item {
                Text(stringResource(R.string.inspector_paused), style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.testTag("inspector_paused"))
            }
            if (inspector.entries.isEmpty()) item {
                Text(stringResource(R.string.inspector_empty), modifier = Modifier.testTag("inspector_empty"))
            }
            itemsIndexed(inspector.entries) { index, request -> InspectorRow(request, Modifier.testTag("inspector_row_$index")) }
        }
    }
}

@Composable
private fun InspectorRow(request: InspectedRequest, modifier: Modifier) {
    val time = Instant.ofEpochMilli(request.time).atZone(ZoneId.systemDefault()).toLocalTime().format(TIME)
    val party = when (request.party) {
        "first" -> stringResource(R.string.inspector_party_first)
        "third" -> stringResource(R.string.inspector_party_third)
        else -> stringResource(R.string.inspector_party_unknown)
    }
    Column(modifier.fillMaxWidth().semantics(mergeDescendants = true) {}.padding(vertical = 4.dp)) {
        Text("$time · ${stringResource(actionLabel(request.action))}", style = MaterialTheme.typography.bodyMedium)
        Text("${request.type} · $party · ${request.target}", style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

private fun actionLabel(action: String): Int = when (action) {
    "blocked" -> R.string.inspector_action_blocked
    "replaced" -> R.string.inspector_action_replaced
    "allowed" -> R.string.inspector_action_allowed
    "off" -> R.string.inspector_action_off
    "transport-upgraded" -> R.string.inspector_action_upgraded
    "transport-blocked" -> R.string.inspector_action_transport_blocked
    else -> R.string.inspector_action_unavailable
}
