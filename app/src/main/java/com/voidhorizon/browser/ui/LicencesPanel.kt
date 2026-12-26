package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.notices.Licence
import com.voidhorizon.browser.notices.NoticesAsset

/**
 * Offline third-party notices: components grouped by licence, with version, source
 * location and note, and the full licence text where one ships. Everything is plain
 * selectable text read from the app's own assets; nothing opens a page or the network.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LicencesPanel(dismiss: () -> Unit) {
    val context = LocalContext.current
    val notices = remember { NoticesAsset.load(context) }
    var shown by remember { mutableStateOf<Licence?>(null) }
    shown?.let { licence -> LicenceTextSheet(licence) { shown = null } }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        LazyColumn(
            modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp).testTag("licences_list"),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            item {
                Text(
                    stringResource(R.string.licences_title),
                    style = MaterialTheme.typography.headlineSmall,
                    modifier = Modifier.semantics { heading() },
                )
            }
            item {
                SelectionContainer {
                    Column(modifier = Modifier.fillMaxWidth().testTag("licences_app")) {
                        Text(stringResource(R.string.licences_app), style = MaterialTheme.typography.bodyMedium)
                        Text(
                            stringResource(R.string.licences_source, stringResource(R.string.licences_app_url)),
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                }
            }
            item {
                Text(
                    stringResource(R.string.licences_intro, notices.components.size),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            notices.licences.forEach { licence ->
                item(key = "licence-${licence.id}") {
                    HorizontalDivider()
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            licence.title,
                            style = MaterialTheme.typography.titleMedium,
                            modifier = Modifier.weight(1f).semantics { heading() }.testTag("licence_${licence.id}"),
                        )
                        if (licence.textPath != null) {
                            TextButton(
                                onClick = { shown = licence },
                                modifier = Modifier.testTag("licence_text_${licence.id}"),
                            ) { Text(stringResource(R.string.licences_show_text)) }
                        }
                    }
                    if (licence.textPath == null) {
                        Text(
                            stringResource(R.string.licences_terms_at, licence.url),
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                items(notices.componentsFor(licence), key = { "component-${licence.id}-${it.name}" }) { component ->
                    SelectionContainer {
                        Column(modifier = Modifier.fillMaxWidth().padding(start = 8.dp)) {
                            Text("${component.name} ${component.version}", style = MaterialTheme.typography.bodyMedium)
                            component.note?.let {
                                Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                            component.source?.let {
                                Text(
                                    stringResource(R.string.licences_source, it),
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                        }
                    }
                }
            }
            item {
                TextButton(onClick = dismiss, modifier = Modifier.padding(bottom = 16.dp).testTag("licences_close")) {
                    Text(stringResource(R.string.licences_close))
                }
            }
        }
    }
}

/**
 * One licence's full text, split into paragraphs so long texts scroll lazily. The files are
 * hard-wrapped for ~80 columns; each paragraph is reflowed so it reads at phone width.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun LicenceTextSheet(licence: Licence, dismiss: () -> Unit) {
    val context = LocalContext.current
    val paragraphs = remember(licence.id) {
        NoticesAsset.text(context, licence).orEmpty().replace("\r\n", "\n")
            .split(Regex("\n\\s*\n"))
            .filter { it.isNotBlank() }
            .map { paragraph -> paragraph.lines().joinToString(" ") { it.trim() } }
    }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        Text(
            licence.title,
            style = MaterialTheme.typography.titleLarge,
            modifier = Modifier.padding(horizontal = 16.dp).semantics { heading() },
        )
        SelectionContainer {
            LazyColumn(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp).testTag("licence_text"),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                items(paragraphs) { paragraph ->
                    Text(paragraph, style = MaterialTheme.typography.bodySmall)
                }
            }
        }
    }
}
