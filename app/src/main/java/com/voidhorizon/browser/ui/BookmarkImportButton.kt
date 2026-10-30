package com.voidhorizon.browser.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.profile.BookmarkImport
import com.voidhorizon.browser.profile.BookmarkImportFile
import com.voidhorizon.browser.profile.BookmarkStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runInterruptible
import kotlinx.coroutines.withTimeout
import kotlinx.coroutines.TimeoutCancellationException

/** Preview is ephemeral. Dismissing the manager cancels its read and can never commit it. */
@Composable
fun BookmarkImportButton(store: BookmarkStore) {
    var parsed by remember { mutableStateOf<BookmarkImport.Parsed?>(null) }
    var busy by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf<Int?>(null) }
    val scope = rememberCoroutineScope()
    val resolver = LocalContext.current.contentResolver
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null && !busy) {
            busy = true; status = null
            scope.launch {
                try {
                    parsed = withTimeout(30_000) { runInterruptible(Dispatchers.IO) { BookmarkImportFile.read(resolver, uri) } }
                } catch (_: TimeoutCancellationException) { status = R.string.bookmarks_import_invalid
                } catch (e: CancellationException) { throw e }
                catch (_: Exception) { status = R.string.bookmarks_import_invalid }
                finally { busy = false }
            }
        }
    }
    Column {
        TextButton(onClick = { launcher.launch(arrayOf("text/html", "application/xhtml+xml", "text/plain")) },
            enabled = !busy && parsed == null && store.problem != BookmarkStore.Problem.NEWER_VERSION,
            modifier = Modifier.testTag("bookmarks_import")) { Text(stringResource(R.string.bookmarks_import)) }
        if (busy) Text(stringResource(R.string.bookmarks_import_reading), Modifier.testTag("bookmarks_import_reading"))
        status?.let { Text(stringResource(it), Modifier.testTag("bookmarks_import_status")) }
    }
    parsed?.let { data ->
        BookmarkImportPreview(data, store, done = { ok ->
            parsed = null
            if (ok != null) status = if (ok) R.string.bookmarks_import_done else R.string.bookmarks_import_failed
        })
    }
}

/** Shared with phone tests; only the explicit confirmation can write normal bookmarks. */
@Composable
fun BookmarkImportPreview(data: BookmarkImport.Parsed, store: BookmarkStore, done: (Boolean?) -> Unit) {
    val plan = remember(data, store.bookmarks.toList(), store.folders.toList()) {
        BookmarkImport.plan(data, store.bookmarks.toList(), store.folders.toList())
    }
    AlertDialog(onDismissRequest = { done(null) },
        title = { Text(stringResource(R.string.bookmarks_import_preview)) },
        text = {
            Column(Modifier.heightIn(max = 320.dp).verticalScroll(rememberScrollState()).testTag("bookmark_import_preview")) {
                Text(stringResource(R.string.bookmarks_import_counts, plan.added, plan.addedFolders, plan.duplicates,
                    plan.unsafe, plan.separate, plan.limited))
                if (plan.addedFolders > 0) Text(plan.folders.drop(plan.beforeFolders.size).joinToString("\n") { it.name })
                Text(stringResource(R.string.bookmarks_import_note))
            }
        },
        confirmButton = { TextButton(onClick = { done(store.import(plan)) },
            enabled = plan.added > 0 || plan.addedFolders > 0, modifier = Modifier.testTag("bookmark_import_confirm")) {
            Text(stringResource(R.string.bookmarks_import_save))
        } },
        dismissButton = { TextButton(onClick = { done(null) }, modifier = Modifier.testTag("bookmark_import_cancel")) {
            Text(stringResource(R.string.bookmark_cancel))
        } },
    )
}
