package com.voidhorizon.browser.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.AddressSuggestions
import com.voidhorizon.browser.profile.BookmarkStore
import com.voidhorizon.browser.profile.HistoryStore

/** Up to five local matches under the address bar; a tap opens that address in this tab. */
@Composable
fun AddressSuggestionRows(input: String, bookmarks: BookmarkStore, history: HistoryStore, open: (String) -> Unit) {
    val rows = AddressSuggestions.suggest(input, bookmarks.bookmarks, history.entries, System.currentTimeMillis())
    if (rows.isEmpty()) return
    Column(Modifier.fillMaxWidth().testTag("address_suggestions")) {
        rows.forEachIndexed { index, row ->
            val bookmarkLabel = stringResource(R.string.suggestion_bookmark)
            val label = stringResource(R.string.suggestion_open, row.shown) +
                (if (row.bookmark) ", $bookmarkLabel" else "")
            Column(
                Modifier.testTag("suggestion_$index").fillMaxWidth().heightIn(min = 48.dp)
                    .clickable(role = Role.Button) { open(row.url) }
                    .clearAndSetSemantics { contentDescription = label }
                    .padding(horizontal = 16.dp, vertical = 6.dp),
            ) {
                if (row.title.isNotEmpty()) {
                    Text((if (row.bookmark) "★ " else "") + row.title, maxLines = 1, overflow = TextOverflow.Ellipsis,
                        style = MaterialTheme.typography.bodyMedium)
                }
                // Two lines: long addresses often differ only near the end.
                Text((if (row.bookmark && row.title.isEmpty()) "★ " else "") + row.shown, maxLines = 2,
                    overflow = TextOverflow.Ellipsis, style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary)
            }
            HorizontalDivider()
        }
    }
}
