package com.voidhorizon.browser.ui

import android.content.ClipData
import android.content.ClipDescription
import android.content.ClipboardManager
import android.content.Context
import android.os.Build
import android.os.PersistableBundle
import android.widget.Toast
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.LinkMenu
import com.voidhorizon.browser.browser.LinkMenu.Action
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.download.ImageFetch
import com.voidhorizon.browser.prompts.PromptValues

/**
 * The long-press menu for a link or image on the selected tab's page (Slice 2). The heading is
 * the app's own (the link's host); the address and link text are bounded plain text. Opening
 * adds a tab that loads only when selected; nothing here touches the current page or its media.
 */
@Composable
fun LinkMenuDialog(tab: BrowserTab, tabs: TabManager, images: ImageFetch?) {
    val menu = tab.linkMenu ?: return
    val context = LocalContext.current
    val actions = menu.actions(tab.isPrivate).filter { images != null || it !in FETCHES }
    AlertDialog(
        onDismissRequest = tab::dismissLinkMenu,
        modifier = Modifier.testTag("ctx_menu"),
        title = {
            Text(menu.heading, maxLines = 2, overflow = TextOverflow.Ellipsis, modifier = Modifier.testTag("ctx_heading"))
        },
        text = {
            Column(Modifier.heightIn(max = 480.dp).verticalScroll(rememberScrollState())) {
                (menu.link ?: menu.image)?.let {
                    Text(PromptValues.text(it, 500), style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 3, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.testTag("ctx_url"))
                }
                if (menu.linkText.isNotEmpty()) {
                    Text(menu.linkText, maxLines = 2, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.padding(top = 4.dp).testTag("ctx_text"))
                }
                menu.separateNetwork?.let { network ->
                    Text(stringResource(if (network == AddressResult.Network.TOR) R.string.notice_onion else R.string.notice_i2p),
                        color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall,
                        modifier = Modifier.padding(top = 4.dp).testTag("ctx_network"))
                }
                HorizontalDivider(Modifier.padding(vertical = 8.dp))
                actions.forEach { action ->
                    MenuRow(label(action, menu, tab.isPrivate), tag(action)) {
                        tab.dismissLinkMenu()
                        perform(action, menu, tab, tabs, images, context)
                    }
                }
                if (tab.isPrivate && actions.any { it in COPIES }) {
                    Text("Private tab: copying puts it on the phone's clipboard, which other apps can read.",
                        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(top = 8.dp).testTag("ctx_private_note"))
                }
            }
        },
        confirmButton = {
            TextButton(onClick = tab::dismissLinkMenu, modifier = Modifier.testTag("ctx_cancel")) { Text("Cancel") }
        },
    )
}

private val COPIES = setOf(Action.COPY_LINK, Action.COPY_LINK_TEXT, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS)

/** Slice 10a: actions that fetch the picture again (ImageFetch). */
private val FETCHES = setOf(Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE)

@Composable
private fun MenuRow(label: String, tag: String, onClick: () -> Unit) {
    Text(
        label,
        style = MaterialTheme.typography.bodyLarge,
        color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp).clickable(role = Role.Button, onClick = onClick)
            .padding(vertical = 12.dp).testTag(tag),
    )
}

private fun label(action: Action, menu: LinkMenu, inPrivateTab: Boolean): String = when (action) {
    Action.OPEN_TAB -> "Open in new tab"
    Action.OPEN_PRIVATE_TAB -> if (inPrivateTab) "Open in new private tab" else "Open in private tab"
    Action.COPY_LINK -> when (menu.link?.let { LinkMenu.scheme(it) }) {
        "mailto" -> "Copy email address"
        "tel" -> "Copy phone number"
        else -> "Copy link"
    }
    Action.COPY_LINK_TEXT -> "Copy link text"
    Action.OPEN_IMAGE -> if (inPrivateTab) "Open image in new private tab" else "Open image in new tab"
    Action.DOWNLOAD_IMAGE -> "Download image"
    Action.COPY_IMAGE -> "Copy image"
    Action.COPY_IMAGE_ADDRESS -> "Copy image address"
}

private fun tag(action: Action): String = when (action) {
    Action.OPEN_TAB -> "ctx_open_tab"
    Action.OPEN_PRIVATE_TAB -> "ctx_open_private"
    Action.COPY_LINK -> "ctx_copy_link"
    Action.COPY_LINK_TEXT -> "ctx_copy_text"
    Action.OPEN_IMAGE -> "ctx_open_image"
    Action.DOWNLOAD_IMAGE -> "ctx_download_image"
    Action.COPY_IMAGE -> "ctx_copy_picture"
    Action.COPY_IMAGE_ADDRESS -> "ctx_copy_image"
}

private fun perform(action: Action, menu: LinkMenu, tab: BrowserTab, tabs: TabManager, images: ImageFetch?, context: Context) {
    when (action) {
        Action.OPEN_TAB -> menu.openLink?.let { tabs.openInBackground(it, privateMode = false, from = tab) }
        Action.OPEN_PRIVATE_TAB -> menu.openLink?.let { tabs.openInBackground(it, privateMode = true, from = tab) }
        Action.OPEN_IMAGE -> menu.image?.let { tabs.openInBackground(it, privateMode = tab.isPrivate, from = tab) }
        Action.COPY_LINK -> menu.link?.let { copy(context, "Link", LinkMenu.copyText(it), tab.isPrivate) }
        Action.COPY_LINK_TEXT -> copy(context, "Link text", menu.linkText, tab.isPrivate)
        Action.DOWNLOAD_IMAGE -> menu.image?.let { images?.start(tab, it, ImageFetch.Purpose.DOWNLOAD) }
        Action.COPY_IMAGE -> menu.image?.let { images?.start(tab, it, ImageFetch.Purpose.COPY) }
        Action.COPY_IMAGE_ADDRESS -> menu.image?.let { copy(context, "Image address", it, tab.isPrivate) }
    }
}

/** Writes plain text to the system clipboard only on the user's tap; private copies are marked sensitive. */
private fun copy(context: Context, label: String, text: String, sensitive: Boolean) {
    val clip = ClipData.newPlainText(label, text)
    if (sensitive && Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
        clip.description.extras = PersistableBundle().apply { putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true) }
    }
    context.getSystemService(ClipboardManager::class.java)?.setPrimaryClip(clip)
    // Android 13+ confirms copies itself; older versions get a short confirmation.
    if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) Toast.makeText(context, "Copied", Toast.LENGTH_SHORT).show()
}
