package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.profile.SessionStore

@Composable
fun SessionNotice(store: SessionStore?) {
    val message = when (store?.problem) {
        SessionStore.Problem.UNREADABLE_KEPT -> "Saved tabs could not be read. The original file was kept for recovery."
        SessionStore.Problem.RECOVERY_FAILED -> "Saved tabs could not be read or moved aside. The original file is protected; tab saving is disabled."
        SessionStore.Problem.NEWER_VERSION -> "Saved tabs belong to a newer app version. The file is protected; tab saving is disabled."
        SessionStore.Problem.WRITE_FAILED -> "Tabs could not be saved. The previous saved session is still available."
        null -> return
    }
    Text(message, modifier = Modifier.padding(12.dp), color = MaterialTheme.colorScheme.error,
        style = MaterialTheme.typography.bodySmall)
}
