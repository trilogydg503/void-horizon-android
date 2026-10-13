package com.voidhorizon.browser.ui

import android.view.WindowManager
import androidx.activity.compose.LocalActivity
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R

/** Hide screenshots and task previews while any private page is alive, including transitions. */
@Composable
fun PrivateWindow(hasPrivateTabs: Boolean) {
    val window = LocalActivity.current?.window
    DisposableEffect(window, hasPrivateTabs) {
        if (hasPrivateTabs) window?.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
        else window?.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
        onDispose { window?.clearFlags(WindowManager.LayoutParams.FLAG_SECURE) }
    }
}

@Composable
fun PrivateTabNotice() {
    Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp).testTag("private_notice")) {
        Text(stringResource(R.string.private_label), color = MaterialTheme.colorScheme.primary,
            style = MaterialTheme.typography.labelLarge)
        Text(stringResource(R.string.private_disclosure), style = MaterialTheme.typography.bodySmall)
    }
}
