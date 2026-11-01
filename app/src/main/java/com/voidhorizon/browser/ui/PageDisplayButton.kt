package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Switch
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
import com.voidhorizon.browser.engine.PageDisplaySettings
import com.voidhorizon.browser.engine.PageTextSize

@Composable
fun PageDisplayButton(settings: PageDisplaySettings) {
    var open by remember { mutableStateOf(false) }
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); open = true },
        modifier = Modifier.testTag("page_display_open")) { Text(stringResource(R.string.page_display_title)) }
    if (open) AlertDialog(
        onDismissRequest = { open = false },
        title = { Text(stringResource(R.string.page_display_title)) },
        text = {
            Column(Modifier.heightIn(max = 360.dp).verticalScroll(rememberScrollState())) {
                Text(stringResource(R.string.page_display_note), style = MaterialTheme.typography.bodySmall)
                PageTextSize.entries.forEach { size ->
                    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp)
                        .selectable(settings.textSize == size, role = Role.RadioButton, onClick = { settings.select(size) })
                        .testTag("page_text_${size.name}"), verticalAlignment = Alignment.CenterVertically) {
                        RadioButton(settings.textSize == size, onClick = null)
                        Text(if (size == PageTextSize.SYSTEM) stringResource(R.string.page_text_system)
                            else stringResource(R.string.page_text_percent, size.percent!!))
                    }
                }
                Row(Modifier.fillMaxWidth().heightIn(min = 48.dp)
                    .toggleable(settings.forceZoom, role = Role.Switch, onValueChange = settings::allowZoom)
                    .testTag("page_force_zoom"), verticalAlignment = Alignment.CenterVertically) {
                    Text(stringResource(R.string.page_force_zoom), Modifier.weight(1f))
                    Switch(settings.forceZoom, onCheckedChange = null)
                }
                Text(stringResource(R.string.page_force_zoom_note), style = MaterialTheme.typography.bodySmall)
            }
        },
        confirmButton = { TextButton(onClick = { open = false }, Modifier.testTag("page_display_close")) {
            Text(stringResource(R.string.page_display_done))
        } },
        dismissButton = { TextButton(onClick = settings::reset, Modifier.testTag("page_display_reset")) {
            Text(stringResource(R.string.page_display_reset))
        } },
    )
}
