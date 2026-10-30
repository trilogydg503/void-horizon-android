package com.voidhorizon.browser.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.TabManager

/** Tab switcher: select, close, new tab. Page titles are untrusted, shown as plain single-line text. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TabsPanel(tabs: TabManager, dismiss: () -> Unit) {
    var recent by remember { mutableStateOf(false) }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        LazyColumn(modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            item { Column {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    stringResource(R.string.tabs_title, tabs.tabs.size),
                    style = MaterialTheme.typography.headlineSmall,
                    modifier = Modifier.weight(1f).semantics { heading() },
                )
                TextButton(
                    onClick = { if (tabs.newTab() != null) dismiss() },
                    enabled = tabs.canOpen,
                    modifier = Modifier.testTag("tabs_new"),
                ) { Text(stringResource(R.string.tabs_new)) }
            }
            TextButton(
                onClick = { if (tabs.newTab(privateMode = true) != null) dismiss() },
                enabled = tabs.canOpen, modifier = Modifier.testTag("tabs_new_private"),
            ) { Text(stringResource(R.string.tabs_new_private)) }
            if (!tabs.canOpen) {
                Text(
                    stringResource(R.string.tabs_limit, TabManager.MAX_TABS),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            if (!tabs.selected.isPrivate) {
                TextButton(onClick = { if (tabs.reopenClosed() != null) dismiss() },
                    enabled = tabs.canOpen && tabs.recentlyClosed.isNotEmpty(),
                    modifier = Modifier.testTag("tabs_undo_close")) { Text("Undo close · reopen last tab") }
                TextButton(onClick = { recent = !recent }, modifier = Modifier.testTag("tabs_recent")) {
                    Text(if (recent) "Show open tabs" else "Recently closed (${tabs.recentlyClosed.size})")
                }
            }
            } }
            if (recent && !tabs.selected.isPrivate) {
                item { Column {
                    Text("Recently closed · this run only", modifier = Modifier.semantics { heading() })
                    TextButton(onClick = tabs::clearRecentlyClosed, modifier = Modifier.testTag("tabs_recent_clear")) { Text("Clear recently closed") }
                } }
                    itemsIndexed(tabs.recentlyClosed) { index, address ->
                        TextButton(onClick = { if (tabs.reopenClosed(address) != null) dismiss() },
                            enabled = tabs.canOpen, modifier = Modifier.fillMaxWidth().testTag("tabs_reopen_$index")) {
                            Text(com.voidhorizon.browser.prompts.PromptValues.text(address, 500), maxLines = 2, overflow = TextOverflow.Ellipsis)
                        }
                    }
            } else {
                itemsIndexed(tabs.tabs, key = { _, tab -> System.identityHashCode(tab) }) { index, tab ->
                    TabRow(index, tab, selected = tab === tabs.selected, onSelect = {
                        tabs.select(tab)
                        dismiss()
                    }, onClose = { tabs.close(tab) })
                }
            }
        }
    }
}

@Composable
private fun TabRow(index: Int, tab: BrowserTab, selected: Boolean, onSelect: () -> Unit, onClose: () -> Unit) {
    val label = tabLabel(tab)
    val closeLabel = stringResource(R.string.tabs_close, label)
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier
            .fillMaxWidth()
            .background(if (selected) MaterialTheme.colorScheme.surfaceVariant else MaterialTheme.colorScheme.surface)
            .selectable(selected = selected, role = Role.Tab, onClick = onSelect)
            .padding(start = 12.dp, top = 6.dp, bottom = 6.dp)
            .testTag("tab_row_$index"),
    ) {
        Column(modifier = Modifier.weight(1f)) {
            if (tab.isPrivate) Text(stringResource(R.string.private_label), color = MaterialTheme.colorScheme.primary)
            Text(label, maxLines = 1, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyLarge)
            if (tab.url.isNotEmpty()) {
                Text(
                    tab.url,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        TextButton(
            onClick = onClose,
            modifier = Modifier
                .size(48.dp)
                .semantics { contentDescription = closeLabel }
                .testTag("tab_close_$index"),
        ) { Text("✕", style = MaterialTheme.typography.titleMedium) }
    }
}

@Composable
private fun tabLabel(tab: BrowserTab): String =
    tab.title.replace(Regex("\\s+"), " ").trim().take(120).ifEmpty {
        tab.url.ifEmpty { stringResource(R.string.tabs_blank) }
    }
