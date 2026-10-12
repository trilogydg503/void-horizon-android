package com.voidhorizon.browser.ui

import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.foundation.layout.Column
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
    val provider = stringResource(
        if (settings.provider == SearchProvider.DUCKDUCKGO) R.string.search_duckduckgo else R.string.search_disabled,
    )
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
                            Text(stringResource(
                                if (choice == SearchProvider.DUCKDUCKGO) R.string.search_duckduckgo else R.string.search_disabled,
                            ))
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { open = false }) { Text(stringResource(R.string.notice_dismiss)) }
            },
        )
    }
}
