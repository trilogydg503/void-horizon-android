package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.engine.AppTheme
import com.voidhorizon.browser.engine.AppearanceSettings

/** Appearance → Theme: Dark (default), Light or System default. Applies at once, without reloading pages. */
@Composable
fun AppearanceButton(settings: AppearanceSettings) {
    var open by remember { mutableStateOf(false) }
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); open = true },
        modifier = Modifier.testTag("appearance_open")) { Text(stringResource(R.string.appearance_title)) }
    if (open) AlertDialog(
        onDismissRequest = { open = false },
        title = { Text(stringResource(R.string.appearance_title)) },
        text = {
            Column(Modifier.heightIn(max = 360.dp).verticalScroll(rememberScrollState())) {
                Text(stringResource(R.string.appearance_theme), style = MaterialTheme.typography.titleSmall)
                Column(Modifier.selectableGroup()) {
                    AppTheme.entries.forEach { choice ->
                        Row(Modifier.fillMaxWidth().heightIn(min = 48.dp)
                            .selectable(settings.theme == choice, role = Role.RadioButton, onClick = { settings.select(choice) })
                            .testTag("theme_${choice.name}"), verticalAlignment = Alignment.CenterVertically) {
                            RadioButton(settings.theme == choice, onClick = null)
                            Text(stringResource(when (choice) {
                                AppTheme.DARK -> R.string.theme_dark
                                AppTheme.LIGHT -> R.string.theme_light
                                AppTheme.SYSTEM -> R.string.theme_system
                            }), Modifier.padding(start = 8.dp))
                        }
                    }
                }
                Text(stringResource(R.string.appearance_note), style = MaterialTheme.typography.bodySmall)
            }
        },
        confirmButton = { TextButton(onClick = { open = false }, Modifier.testTag("appearance_close")) {
            Text(stringResource(R.string.page_display_done))
        } },
    )
}
