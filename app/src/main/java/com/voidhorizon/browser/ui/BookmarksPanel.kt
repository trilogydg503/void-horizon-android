package com.voidhorizon.browser.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.profile.Bookmark
import com.voidhorizon.browser.profile.BookmarkExport
import com.voidhorizon.browser.profile.BookmarkExportFile
import com.voidhorizon.browser.profile.BookmarkFolder
import com.voidhorizon.browser.profile.BookmarkStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** The Unfiled view; any other non-null view value is a folder id. */
private const val UNFILED = ""

/**
 * Bookmark manager: open, open in a new tab, edit (title and folder), delete, filter; one level
 * of folders (Slice 6a) and Export… to a file the user picks. Titles are plain single-line text.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun BookmarksPanel(store: BookmarkStore, tabs: TabManager, dismiss: () -> Unit) {
    var filter by remember { mutableStateOf("") }
    var editing by remember { mutableStateOf<Bookmark?>(null) }
    // null = All, UNFILED = Unfiled, otherwise a folder id.
    var view by remember { mutableStateOf<String?>(null) }
    var creating by remember { mutableStateOf(false) }
    var renamingFolder by remember { mutableStateOf<BookmarkFolder?>(null) }
    var deletingFolder by remember { mutableStateOf<BookmarkFolder?>(null) }
    // String resource and bookmark count, resolved in composition.
    var exportStatus by remember { mutableStateOf<Pair<Int, Int>?>(null) }
    var pendingExport by remember { mutableStateOf<Pair<String, Int>?>(null) }
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val exporter = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/html")) { uri ->
        val (text, count) = pendingExport ?: return@rememberLauncherForActivityResult
        pendingExport = null
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch {
            val ok = withContext(Dispatchers.IO) { BookmarkExportFile.write(context.contentResolver, uri, text) }
            exportStatus = (if (ok) R.string.bookmarks_export_done else R.string.bookmarks_export_failed) to count
        }
    }
    // A folder that no longer exists falls back to All.
    if (view != null && view != UNFILED && store.folder(view) == null) view = null
    editing?.let { bookmark ->
        EditDialog(bookmark, store.folders, onSave = { title, folderId ->
            store.rename(bookmark.id, title)
            store.move(bookmark.id, folderId)
            editing = null
        }, onCancel = { editing = null })
    }
    if (creating) {
        FolderNameDialog(R.string.bookmarks_folder_create_title, "", onSave = { store.createFolder(it) }, onDone = { creating = false })
    }
    renamingFolder?.let { folder ->
        FolderNameDialog(R.string.bookmarks_folder_rename_title, folder.name, onSave = { store.renameFolder(folder.id, it) },
            onDone = { renamingFolder = null })
    }
    deletingFolder?.let { folder ->
        AlertDialog(
            onDismissRequest = { deletingFolder = null },
            title = { Text(stringResource(R.string.bookmarks_folder_delete_title, folder.name)) },
            text = { Text(stringResource(R.string.bookmarks_folder_delete_text, store.bookmarks.count { it.folderId == folder.id })) },
            confirmButton = {
                TextButton(onClick = { store.removeFolder(folder.id); deletingFolder = null },
                    modifier = Modifier.testTag("folder_delete_confirm")) { Text(stringResource(R.string.bookmarks_folder_delete_confirm)) }
            },
            dismissButton = { TextButton(onClick = { deletingFolder = null }) { Text(stringResource(R.string.bookmark_cancel)) } },
        )
    }
    ModalBottomSheet(onDismissRequest = dismiss, sheetState = rememberModalBottomSheetState(skipPartiallyExpanded = true)) {
        Column(modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(stringResource(R.string.bookmarks_title, store.bookmarks.size), style = MaterialTheme.typography.headlineSmall)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                TextButton(onClick = { creating = true }, modifier = Modifier.testTag("bookmarks_new_folder")) {
                    Text(stringResource(R.string.bookmarks_new_folder))
                }
                TextButton(onClick = {
                    val text = BookmarkExport.html(store.bookmarks.toList(), store.folders.toList())
                    if (text == null) {
                        exportStatus = R.string.bookmarks_export_too_large to 0
                    } else {
                        exportStatus = null
                        pendingExport = text to store.bookmarks.count { com.voidhorizon.browser.profile.BookmarkRules.acceptableUrl(it.url) }
                        exporter.launch(BookmarkExport.FILE_NAME)
                    }
                }, enabled = store.bookmarks.isNotEmpty() || store.folders.isNotEmpty(), modifier = Modifier.testTag("bookmarks_export")) {
                    Text(stringResource(R.string.bookmarks_export))
                }
                BookmarkImportButton(store)
            }
            Text(stringResource(R.string.bookmarks_export_note), style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            exportStatus?.let { (res, count) ->
                Text(stringResource(res, count), style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag("bookmarks_export_status"))
            }
            if (store.folders.isNotEmpty()) {
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(view == null, onClick = { view = null }, label = { Text(stringResource(R.string.bookmarks_all)) },
                        modifier = Modifier.testTag("bookmark_folder_all"))
                    FilterChip(view == UNFILED, onClick = { view = UNFILED }, label = { Text(stringResource(R.string.bookmarks_unfiled)) },
                        modifier = Modifier.testTag("bookmark_folder_unfiled"))
                    store.folders.forEachIndexed { i, folder ->
                        FilterChip(view == folder.id, onClick = { view = folder.id },
                            label = { Text(folder.name, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                            modifier = Modifier.widthIn(max = 240.dp).testTag("bookmark_folder_$i"))
                    }
                }
                store.folder(view)?.let { folder ->
                    Row {
                        TextButton(onClick = { renamingFolder = folder }, modifier = Modifier.testTag("folder_rename")) {
                            Text(stringResource(R.string.bookmarks_folder_rename))
                        }
                        TextButton(onClick = { deletingFolder = folder }, modifier = Modifier.testTag("folder_delete")) {
                            Text(stringResource(R.string.bookmarks_folder_delete))
                        }
                    }
                }
            }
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
            val inView = store.bookmarks.filter {
                when (view) {
                    null -> true
                    UNFILED -> it.folderId == null
                    else -> it.folderId == view
                }
            }
            if (inView.size > 5) {
                OutlinedTextField(
                    value = filter,
                    onValueChange = { filter = it },
                    singleLine = true,
                    placeholder = { Text(stringResource(R.string.bookmarks_filter)) },
                    modifier = Modifier.fillMaxWidth().testTag("bookmarks_filter"),
                )
            }
            val shown = inView.filter {
                filter.isBlank() || it.title.contains(filter.trim(), ignoreCase = true) || it.url.contains(filter.trim(), ignoreCase = true)
            }
            LazyColumn(modifier = Modifier.fillMaxWidth().padding(bottom = 24.dp)) {
                itemsIndexed(shown, key = { _, b -> b.id }) { index, bookmark ->
                    BookmarkRow(
                        index, bookmark, folderName = store.folder(bookmark.folderId)?.name.takeIf { view == null },
                        canOpenNew = tabs.canOpen,
                        onOpen = {
                            tabs.selected.submit(bookmark.url)
                            dismiss()
                        },
                        onOpenNew = {
                            tabs.newTab(privateMode = tabs.selected.isPrivate)?.submit(bookmark.url)
                            dismiss()
                        },
                        onRename = { editing = bookmark },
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
    folderName: String?,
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
            folderName?.let {
                Text("▸ $it", maxLines = 1, overflow = TextOverflow.Ellipsis,
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.primary)
            }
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

/** Title and folder of one bookmark. Folder choices: Unfiled, then the folders in order. */
@Composable
private fun EditDialog(bookmark: Bookmark, folders: List<BookmarkFolder>, onSave: (String, String?) -> Unit, onCancel: () -> Unit) {
    var title by remember(bookmark.id) { mutableStateOf(bookmark.title) }
    var folderId by remember(bookmark.id) { mutableStateOf(bookmark.folderId) }
    AlertDialog(
        onDismissRequest = onCancel,
        title = { Text(stringResource(if (folders.isEmpty()) R.string.bookmark_rename_title else R.string.bookmark_edit_title)) },
        text = {
            Column {
                OutlinedTextField(
                    value = title,
                    onValueChange = { title = it },
                    singleLine = true,
                    modifier = Modifier.testTag("bookmark_rename_field"),
                )
                if (folders.isNotEmpty()) {
                    Text(stringResource(R.string.bookmark_folder_label), style = MaterialTheme.typography.titleSmall,
                        modifier = Modifier.padding(top = 12.dp))
                    Column(Modifier.heightIn(max = 240.dp).verticalScroll(rememberScrollState())) {
                        FolderChoice(stringResource(R.string.bookmarks_unfiled), folderId == null, "bookmark_move_unfiled") { folderId = null }
                        folders.forEachIndexed { i, folder ->
                            FolderChoice(folder.name, folderId == folder.id, "bookmark_move_$i") { folderId = folder.id }
                        }
                    }
                }
            }
        },
        confirmButton = {
            TextButton(onClick = { onSave(title, folderId) }, modifier = Modifier.testTag("bookmark_rename_save")) {
                Text(stringResource(R.string.bookmark_save))
            }
        },
        dismissButton = { TextButton(onClick = onCancel) { Text(stringResource(R.string.bookmark_cancel)) } },
    )
}

@Composable
private fun FolderChoice(name: String, selected: Boolean, tag: String, onSelect: () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)
        .selectable(selected, role = Role.RadioButton, onClick = onSelect).testTag(tag)) {
        RadioButton(selected = selected, onClick = null)
        Text(name, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(start = 8.dp))
    }
}

/** Create or rename a folder; stays open with the reason when the name is refused. */
@Composable
private fun FolderNameDialog(titleRes: Int, initial: String, onSave: (String) -> BookmarkStore.FolderResult, onDone: () -> Unit) {
    var name by remember { mutableStateOf(initial) }
    var error by remember { mutableStateOf<Int?>(null) }
    AlertDialog(
        onDismissRequest = onDone,
        title = { Text(stringResource(titleRes)) },
        text = {
            Column {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it; error = null },
                    singleLine = true,
                    label = { Text(stringResource(R.string.bookmarks_folder_name)) },
                    modifier = Modifier.testTag("folder_name_field"),
                )
                error?.let {
                    Text(stringResource(it), color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall,
                        modifier = Modifier.padding(top = 4.dp).testTag("folder_name_error"))
                }
            }
        },
        confirmButton = {
            TextButton(onClick = {
                when (onSave(name)) {
                    BookmarkStore.FolderResult.OK, BookmarkStore.FolderResult.READ_ONLY -> onDone()
                    BookmarkStore.FolderResult.INVALID -> error = R.string.bookmarks_folder_invalid
                    BookmarkStore.FolderResult.DUPLICATE -> error = R.string.bookmarks_folder_duplicate
                    BookmarkStore.FolderResult.LIMIT -> error = R.string.bookmarks_folder_limit
                }
            }, modifier = Modifier.testTag("folder_name_save")) { Text(stringResource(R.string.bookmark_save)) }
        },
        dismissButton = { TextButton(onClick = onDone) { Text(stringResource(R.string.bookmark_cancel)) } },
    )
}
