package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.browser.BrowserTab

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SitePermissionsButton(tab: BrowserTab) {
    var panel by remember(tab) { mutableStateOf(false) }
    TextButton(onClick = { panel = true }, modifier = Modifier.testTag("permissions_open")) { Text("Permissions") }
    if (panel) ModalBottomSheet(onDismissRequest = { panel = false }, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Site permissions", style = MaterialTheme.typography.headlineSmall)
            Text(tab.permissions.origin ?: "Open a secure page first", modifier = Modifier.testTag("permissions_origin"))
            Text(if (tab.permissions.ask) "Camera, microphone and location: Ask for this page" else "Camera, microphone and location: Blocked", modifier = Modifier.testTag("permissions_state"))
            Text("Each request needs your consent and Android permission. Consent is for this page only; navigation and restart reset it, and nothing is remembered for the site. Frames from other sites and background tabs cannot ask.")
            Text("Site notifications: Blocked. Screen capture is unsupported.")
            TextButton(onClick = { tab.permissions.allowAsking(); panel = false }, enabled = tab.permissions.origin != null && !tab.permissions.ask, modifier = Modifier.testTag("permissions_ask")) { Text("Ask for this page") }
            TextButton(onClick = {
                tab.permissions.block()
                // Explicit revocation reloads only this page, ending captures and its playback.
                if (tab.permissions.active) tab.reload()
                panel = false
            }, enabled = tab.permissions.ask || tab.permissions.active, modifier = Modifier.testTag("permissions_block")) { Text(if (tab.permissions.active) "Block and reload (stops this page's media and location)" else "Block") }
            TextButton(onClick = { panel = false }) { Text("Close") }
        }
    }
}

@Composable
fun CapturePermissionPrompt(tab: BrowserTab) {
    val request = tab.permissions.request ?: return
    val capability = listOfNotNull("camera".takeIf { request.camera }, "microphone".takeIf { request.microphone }, "location".takeIf { request.location }).joinToString(" and ")
    AlertDialog(
        onDismissRequest = { tab.permissions.answer(false) },
        title = { Text(if (request.appCapability) "Enable $capability for VOID HORIZON?" else "Allow $capability?") },
        text = { Text(if (request.appCapability)
            "Current page: ${request.origin}\n\nAndroid must authorize the app first. This does not approve a website; the requesting site must pass a separate consent check before capture."
            else if (request.location) "${request.origin}\n\nShare this device's location with this page for this request only. Android may ask next; Approximate is enough. A page that keeps watching your location can do so until you leave it or Block and reload."
            else "${request.origin}\n\nAllow this capture request only. Navigation resets consent.") },
        confirmButton = { TextButton(onClick = { tab.permissions.answer(true) }, modifier = Modifier.testTag("capture_allow")) { Text(if (request.appCapability) "Continue to Android" else "Allow once") } },
        dismissButton = { TextButton(onClick = { tab.permissions.answer(false) }, modifier = Modifier.testTag("capture_deny")) { Text("Deny") } },
    )
}
