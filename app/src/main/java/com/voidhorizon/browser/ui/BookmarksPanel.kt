package com.voidhorizon.browser.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.profile.Bookmark
import com.voidhorizon.browser.profile.BookmarkStore

/** Bookmark manager: open, open in a new tab, rename, delete, filter. Titles are plain single-line text. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun BookmarksPanel(store: BookmarkStore, tabs: TabManager, dismiss: () -> Unit) {
    var filter by remember { mutableStateOf("") }
    var renaming by remember { mutableStateOf<Bookmark?>(null) }
    renaming?.let { bookmark ->
        RenameDialog(bookmark, onSave = { title ->
            store.rename(bookmark.id, title)
            renaming = null
        }, onCancel = { renaming = null })
    }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        Column(modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(stringResource(R.string.bookmarks_title, store.bookmarks.size), style = MaterialTheme.typography.headlineSmall)
            store.problem?.let { problem ->
                Text(
                    stringResource(
                        when (problem) {
                            BookmarkStore.Problem.UNREADABLE_KEPT -> R.string.bookmarks_problem_unreadable
                            BookmarkStore.Problem.NEWER_VERSION -> R.string.bookmarks_problem_newer
                            BookmarkStore.Problem.WRITE_FAILED -> R.string.bookmarks_problem_write
                        },
                    ),
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.bodySmall,
                )
            }
            if (store.bookmarks.isEmpty()) {
                Text(
                    stringResource(R.string.bookmarks_empty),
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(bottom = 24.dp),
                )
            }
            if (store.bookmarks.size > 5) {
                OutlinedTextField(
                    value = filter,
                    onValueChange = { filter = it },
                    singleLine = true,
                    placeholder = { Text(stringResource(R.string.bookmarks_filter)) },
                    modifier = Modifier.fillMaxWidth().testTag("bookmarks_filter"),
                )
            }
            val shown = store.bookmarks.filter {
                filter.isBlank() || it.title.contains(filter.trim(), ignoreCase = true) || it.url.contains(filter.trim(), ignoreCase = true)
            }
            LazyColumn(modifier = Modifier.fillMaxWidth().padding(bottom = 24.dp)) {
                itemsIndexed(shown, key = { _, b -> b.id }) { index, bookmark ->
                    BookmarkRow(
                        index, bookmark, canOpenNew = tabs.canOpen,
                        onOpen = {
                            tabs.selected.submit(bookmark.url)
                            dismiss()
                        },
                        onOpenNew = {
                            tabs.newTab(privateMode = tabs.selected.isPrivate)?.submit(bookmark.url)
                            dismiss()
                        },
                        onRename = { renaming = bookmark },
                        onDelete = { store.remove(bookmark.id) },
                    )
                }
            }
        }
    }
}

@Composable
private fun BookmarkRow(
    index: Int,
    bookmark: Bookmark,
    canOpenNew: Boolean,
    onOpen: () -> Unit,
    onOpenNew: () -> Unit,
    onRename: () -> Unit,
    onDelete: () -> Unit,
) {
    Row(
        verticalAlignment = Alignment.CenterVertically,
        modifier = Modifier.fillMaxWidth().clickable(onClick = onOpen).padding(start = 4.dp, top = 4.dp, bottom = 4.dp)
            .testTag("bookmark_row_$index"),
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(bookmark.title, maxLines = 1, overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodyLarge)
            Text(
                bookmark.url, maxLines = 1, overflow = TextOverflow.Ellipsis,
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        RowButton("⧉", stringResource(R.string.bookmark_open_new, bookmark.title), "bookmark_new_$index", canOpenNew, onOpenNew)
        RowButton("✎", stringResource(R.string.bookmark_rename, bookmark.title), "bookmark_rename_$index", true, onRename)
        RowButton("✕", stringResource(R.string.bookmark_delete, bookmark.title), "bookmark_delete_$index", true, onDelete)
    }
}

@Composable
private fun RowButton(glyph: String, label: String, tag: String, enabled: Boolean, onClick: () -> Unit) {
    TextButton(
        onClick = onClick,
        enabled = enabled,
        modifier = Modifier.size(48.dp).semantics { contentDescription = label }.testTag(tag),
    ) { Text(glyph, style = MaterialTheme.typography.titleMedium) }
}

@Composable
private fun RenameDialog(bookmark: Bookmark, onSave: (String) -> Unit, onCancel: () -> Unit) {
    var title by remember(bookmark.id) { mutableStateOf(bookmark.title) }
    AlertDialog(
        onDismissRequest = onCancel,
        title = { Text(stringResource(R.string.bookmark_rename_title)) },
        text = {
            OutlinedTextField(
                value = title,
                onValueChange = { title = it },
                singleLine = true,
                modifier = Modifier.testTag("bookmark_rename_field"),
            )
        },
        confirmButton = {
            TextButton(onClick = { onSave(title) }, modifier = Modifier.testTag("bookmark_rename_save")) {
                Text(stringResource(R.string.bookmark_save))
            }
        },
        dismissButton = { TextButton(onClick = onCancel) { Text(stringResource(R.string.bookmark_cancel)) } },
    )
}
