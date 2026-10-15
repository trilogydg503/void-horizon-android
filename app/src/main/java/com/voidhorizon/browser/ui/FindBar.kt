package com.voidhorizon.browser.ui

import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.FindInPage

/** Opens the find bar for the current page. */
@Composable
fun FindButton(tab: BrowserTab) {
    TextButton(onClick = tab.find::show, enabled = tab.started, modifier = Modifier.testTag("find_open")) {
        Text(stringResource(R.string.find_open))
    }
}

/** Find in page: as-you-type search, match count, previous/next, match case, close. */
@Composable
fun FindBar(find: FindInPage) {
    val focus = remember { FocusRequester() }
    val keyboard = LocalSoftwareKeyboardController.current
    var text by remember { mutableStateOf(find.query) }
    LaunchedEffect(Unit) { focus.requestFocus() }
    val fieldLabel = stringResource(R.string.find_hint)
    val count = find.matches?.let { if (it.total == 0) stringResource(R.string.find_none) else stringResource(R.string.find_count, it.current, it.total) }.orEmpty()

    Row(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        OutlinedTextField(
            value = text,
            onValueChange = { value ->
                text = value.take(FindInPage.MAX_QUERY)
                find.search(text)
            },
            singleLine = true,
            placeholder = { Text(fieldLabel) },
            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search, autoCorrectEnabled = false),
            keyboardActions = KeyboardActions(onSearch = { find.next() }),
            textStyle = MaterialTheme.typography.bodyMedium,
            modifier = Modifier
                .weight(1f)
                .focusRequester(focus)
                .testTag("find_field")
                .semantics { contentDescription = fieldLabel },
        )
        Text(
            count,
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier
                .padding(horizontal = 6.dp)
                .testTag("find_count")
                .semantics { liveRegion = LiveRegionMode.Polite },
        )
        FindAction("↑", stringResource(R.string.cd_find_previous), "find_previous", find::previous)
        FindAction("↓", stringResource(R.string.cd_find_next), "find_next", find::next)
        val matchCase = stringResource(R.string.cd_find_match_case)
        TextButton(
            onClick = find::toggleMatchCase,
            modifier = Modifier
                .size(48.dp)
                .testTag("find_match_case")
                .semantics { contentDescription = matchCase; selected = find.matchCase },
        ) {
            Text(
                "Aa",
                fontWeight = if (find.matchCase) FontWeight.Bold else FontWeight.Normal,
                color = if (find.matchCase) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        FindAction("✕", stringResource(R.string.cd_find_close), "find_close") {
            keyboard?.hide()
            find.close()
        }
    }
}

@Composable
private fun FindAction(glyph: String, label: String, tag: String, onClick: () -> Unit) {
    TextButton(
        onClick = onClick,
        modifier = Modifier
            .size(48.dp)
            .testTag(tag)
            .semantics { contentDescription = label },
    ) { Text(glyph, style = MaterialTheme.typography.titleLarge) }
}
