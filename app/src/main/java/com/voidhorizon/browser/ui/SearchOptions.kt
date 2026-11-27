package com.voidhorizon.browser.ui

import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
import androidx.compose.ui.Alignment
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.res.stringResource
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.SearchProvider
import com.voidhorizon.browser.browser.SearchSettings

@Composable
fun SearchOptions(settings: SearchSettings) {
    var open by remember { mutableStateOf(false) }
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    val provider = stringResource(settings.provider.label())
    TextButton(onClick = {
        keyboard?.hide()
        focus.clearFocus(force = true)
        open = true
    }, modifier = Modifier.testTag("search_settings")) {
        Text(stringResource(R.string.search_current, provider))
    }
    if (open) {
        AlertDialog(
            onDismissRequest = { open = false },
            title = { Text(stringResource(R.string.search_title)) },
            text = {
                Column {
                    Text(stringResource(R.string.search_disclosure))
                    SearchProvider.entries.forEach { choice ->
                        TextButton(
                            onClick = { settings.select(choice); open = false },
                            modifier = Modifier.testTag("search_${choice.name}"),
                        ) {
                            Text(stringResource(choice.label()))
                        }
                    }
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth().padding(top = 8.dp)
                            .toggleable(settings.suggestions, role = Role.Switch,
                                onValueChange = settings::enableSuggestions)
                            .testTag("search_suggestions"),
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text(stringResource(R.string.search_suggestions_title))
                            Text(stringResource(R.string.search_suggestions_desc), style = MaterialTheme.typography.bodySmall)
                        }
                        Switch(settings.suggestions, onCheckedChange = null)
                    }
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth().padding(top = 8.dp)
                            .toggleable(settings.inlineCompletion, role = Role.Switch,
                                onValueChange = settings::enableInlineCompletion)
                            .testTag("search_inline"),
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text(stringResource(R.string.search_inline_title))
                            Text(stringResource(R.string.search_inline_desc), style = MaterialTheme.typography.bodySmall)
                        }
                        Switch(settings.inlineCompletion, onCheckedChange = null)
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { open = false }) { Text(stringResource(R.string.notice_dismiss)) }
            },
        )
    }
}

private fun SearchProvider.label(): Int = when (this) {
    SearchProvider.DUCKDUCKGO -> R.string.search_duckduckgo
    SearchProvider.BING -> R.string.search_bing
    SearchProvider.NONE -> R.string.search_disabled
}
