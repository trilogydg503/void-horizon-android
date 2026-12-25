package com.voidhorizon.browser.ui

import android.content.ClipData
import android.content.ClipDescription
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.ActivityNotFoundException
import android.os.Build
import android.os.PersistableBundle
import android.widget.Toast
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.PageShare

/** A chooser contains plain text only; no file grant, recipient or app is preselected. */
fun pageShareIntent(text: String, title: String): Intent = Intent.createChooser(
    Intent(Intent.ACTION_SEND).apply {
        type = "text/plain"
        putExtra(Intent.EXTRA_TEXT, text)
        putExtra(Intent.EXTRA_SUBJECT, PageShare.title(title))
    }, "Share page",
)

@Composable
fun PageShareButton(tab: BrowserTab, launch: ((Intent) -> Unit)? = null) {
    val context = LocalContext.current
    val url = tab.shareAddress?.let(PageShare::url)
    var expanded by remember(tab, url) { mutableStateOf(false) }
    TextButton(onClick = { expanded = true }, enabled = url != null, modifier = Modifier.testTag("share_open")) { Text("Share") }
    if (!expanded || url == null) return
    val clean = PageShare.clean(url)
    fun copy(text: String) {
        val clip = ClipData.newPlainText("Page link", text)
        if (tab.isPrivate && Build.VERSION.SDK_INT >= 33) clip.description.extras = PersistableBundle().apply {
            putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true)
        }
        context.getSystemService(ClipboardManager::class.java)?.setPrimaryClip(clip)
        if (Build.VERSION.SDK_INT < 33) Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
        expanded = false
    }
    AlertDialog(
        onDismissRequest = { expanded = false },
        modifier = Modifier.testTag("share_panel"),
        title = { Text("Share page") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                Text("Shares the original page address. Cleaning changes only the copied link.")
                if (tab.isPrivate) Text("Private tab: sharing leaves this browser; copying uses the phone's shared clipboard.", modifier = Modifier.testTag("share_private"))
                TextButton(onClick = {
                    expanded = false
                    try { (launch ?: { intent: Intent -> context.startActivity(intent) })(pageShareIntent(url, tab.title)) }
                    catch (_: ActivityNotFoundException) { Toast.makeText(context, "No app can share this link", Toast.LENGTH_SHORT).show() }
                }, modifier = Modifier.testTag("share_send")) { Text("Share via Android…") }
                TextButton(onClick = { copy(url) }, modifier = Modifier.testTag("share_copy")) { Text("Copy link") }
                TextButton(onClick = { clean?.let { copy(it) } }, enabled = clean != null, modifier = Modifier.testTag("share_clean")) { Text("Copy clean link") }
                TextButton(onClick = { copy(PageShare.titleAndLink(tab.title, url)) }, modifier = Modifier.testTag("share_title")) { Text("Copy title + link") }
                Text("Clean links can change site behaviour. Copy link always keeps the original parameters.")
            }
        },
        confirmButton = { TextButton(onClick = { expanded = false }, modifier = Modifier.testTag("share_close")) { Text("Close") } },
    )
}
