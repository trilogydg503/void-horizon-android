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
import com.voidhorizon.browser.engine.CookiePolicy

/** Engine-wide; independent of Horizon Shield's lists and of "Off for this site". */
@Composable
fun ThirdPartyCookies(policy: CookiePolicy) {
    Text(stringResource(R.string.cookies_title), style = MaterialTheme.typography.titleSmall)
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth()
            .toggleable(policy.blockThirdParty, role = Role.Switch, onValueChange = policy::block)
            .testTag("cookies_block_third_party"),
    ) {
        Column(Modifier.weight(1f)) {
            Text(stringResource(R.string.cookies_block_title))
            Text(stringResource(if (policy.blockThirdParty) R.string.cookies_state_blocked else R.string.cookies_state_isolated),
                style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag("cookies_state"))
        }
        Switch(policy.blockThirdParty, onCheckedChange = null)
    }
    Text(stringResource(R.string.cookies_note), style = MaterialTheme.typography.bodySmall)
}
