package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.engine.ShieldStatus

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ShieldPanel(engine: BrowserEngine, tab: BrowserTab, inspect: () -> Unit = {}, dismiss: () -> Unit) {
    val controller = engine.protection
    val page = tab.protection.state
    val active = engine.shield as? ShieldStatus.Active
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        Column(modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text(stringResource(R.string.shield_panel_title), style = MaterialTheme.typography.headlineSmall)
            if (active == null || !controller.connected) {
                Text(stringResource(R.string.shield_controls_unavailable))
            } else if (page == null || tab.loading || page.url != tab.url) {
                Text(stringResource(R.string.shield_no_page))
            } else {
                Text(stringResource(R.string.shield_site, page.site))
                Text(if (page.off) stringResource(R.string.shield_mode_off) else
                    stringResource(if (engine.updates.lists?.strict == true) R.string.shield_level_strict else R.string.shield_level_balanced) +
                        " · " + engine.updates.lists?.lists.orEmpty().joinToString(" + ") { it.title },
                    modifier = Modifier.testTag("shield_site_mode"))
                Text(stringResource(R.string.shield_page_count, "${page.blocked}${if (page.capped) "+" else ""}"),
                    modifier = Modifier.testTag("shield_page_count"))
                TextButton(onClick = { controller.setMode(page, !page.off) },
                    enabled = !controller.changing && page.site.isNotEmpty() && !page.private,
                    modifier = Modifier.testTag("shield_site_toggle")) {
                    Text(stringResource(if (page.off) R.string.shield_turn_on else R.string.shield_turn_off))
                }
                Text(stringResource(R.string.shield_choice_note))
                TextButton(onClick = { dismiss(); tab.reload() }, modifier = Modifier.testTag("shield_reload")) {
                    Text(stringResource(R.string.shield_reload))
                }
                TextButton(onClick = inspect, modifier = Modifier.testTag("inspector_open")) {
                    Text(stringResource(R.string.inspector_open))
                }
            }
            controller.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            ShieldLevelChoice(engine.updates, enabled = active != null && controller.connected, privateTab = tab.isPrivate)
            YouTubeVideoAds(engine.updates, enabled = active != null && controller.connected, privateTab = tab.isPrivate)
            Text(stringResource(R.string.shield_lists), style = MaterialTheme.typography.titleSmall)
            active?.lists?.forEach { Text(it, modifier = Modifier.testTag("shield_list_version")) }
            FilterListUpdates(engine.updates, enabled = active != null && controller.connected)
            ThirdPartyCookies(engine.cookies)
            Text(stringResource(R.string.shield_count_note), style = MaterialTheme.typography.bodySmall)
            Text(stringResource(R.string.shield_gecko), style = MaterialTheme.typography.bodySmall)
            TextButton(onClick = dismiss, modifier = Modifier.testTag("shield_panel_close")) {
                Text(stringResource(R.string.notice_dismiss))
            }
        }
    }
}
