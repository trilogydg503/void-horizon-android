package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.engine.EngineUpdateCheck
import com.voidhorizon.browser.engine.EngineUpdateState

const val MOZILLA_ADVISORIES = "https://www.mozilla.org/security/advisories/"

/** New Tab "about" area: installed engine and the tap-only update check (owner decision 2026-10-23). */
@Composable
fun EngineUpdateSection(check: EngineUpdateCheck, openAdvisories: () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(
            text = stringResource(R.string.engine_version_label, check.installed),
            modifier = Modifier.testTag("engine_version"),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        val state = check.state
        TextButton(
            onClick = check::check,
            enabled = state != EngineUpdateState.Checking,
            modifier = Modifier.testTag("engine_update_check"),
        ) { Text(stringResource(R.string.engine_update_check)) }
        val status = when (state) {
            EngineUpdateState.Idle -> null
            EngineUpdateState.Checking -> stringResource(R.string.engine_update_checking)
            EngineUpdateState.UpToDate -> stringResource(R.string.engine_update_current)
            is EngineUpdateState.Available -> stringResource(R.string.engine_update_available, state.version)
            EngineUpdateState.Failed -> stringResource(R.string.engine_update_failed)
        }
        if (status != null) {
            Text(
                text = status,
                modifier = Modifier.testTag("engine_update_status").semantics { liveRegion = LiveRegionMode.Polite },
                style = MaterialTheme.typography.bodyMedium,
                color = when (state) {
                    is EngineUpdateState.Available -> MaterialTheme.colorScheme.primary
                    EngineUpdateState.Failed -> MaterialTheme.colorScheme.error
                    else -> MaterialTheme.colorScheme.onSurfaceVariant
                },
            )
        }
        if (state is EngineUpdateState.Available) {
            TextButton(onClick = openAdvisories, modifier = Modifier.testTag("engine_update_advisories")) {
                Text(stringResource(R.string.engine_update_advisories))
            }
        }
        Text(
            text = stringResource(R.string.engine_update_disclosure),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}
