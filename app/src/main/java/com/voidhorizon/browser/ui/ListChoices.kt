package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import com.voidhorizon.browser.R
import com.voidhorizon.browser.shield.FilterUpdater

@Composable
fun ListChoices(updates: FilterUpdater, enabled: Boolean) {
    val selection = updates.lists?.selection ?: return
    Text(stringResource(R.string.shield_lists_choices), style = MaterialTheme.typography.titleSmall)
    for ((id, title, checked) in listOf(
        Triple("easylist", "EasyList", selection.easylist),
        Triple("easyprivacy", "EasyPrivacy", selection.easyprivacy),
        Triple("fanboy", "Fanboy’s Annoyance List", selection.fanboy),
    )) {
        val next = when (id) {
            "easylist" -> selection.copy(easylist = !checked)
            "easyprivacy" -> selection.copy(easyprivacy = !checked)
            else -> selection.copy(fanboy = !checked)
        }
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()
            .toggleable(checked, enabled = enabled && next.valid, role = Role.Switch,
                onValueChange = { updates.setSelection(next) }).testTag("shield_list_$id")) {
            Column(Modifier.weight(1f)) {
                Text(title)
                if (id == "fanboy") Text(stringResource(R.string.shield_lists_fanboy_note), style = MaterialTheme.typography.bodySmall)
            }
            Switch(checked, onCheckedChange = null, enabled = enabled && next.valid)
        }
    }
    Text(stringResource(R.string.shield_lists_minimum), style = MaterialTheme.typography.bodySmall)
    Text(stringResource(R.string.shield_lists_ubo_fixed), style = MaterialTheme.typography.bodySmall)
}
