"""Keep the folder selector bounded so 200 folders cannot consume the bookmark sheet."""
from patch_support import apply
apply([('app/src/main/java/com/voidhorizon/browser/ui/BookmarksPanel.kt', [
    ('import androidx.compose.foundation.clickable', 'import androidx.compose.foundation.clickable\nimport androidx.compose.foundation.horizontalScroll\nimport androidx.compose.foundation.layout.widthIn'),
    ('            if (store.folders.isNotEmpty()) {\n                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {',
     '            if (store.folders.isNotEmpty()) {\n                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {'),
    ('modifier = Modifier.testTag("bookmark_folder_$i"))',
     'modifier = Modifier.widthIn(max = 240.dp).testTag("bookmark_folder_$i"))'),
])])
