"""Expose actual tab selection through standard selectable semantics and mark the panel heading."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/ui/TabsPanel.kt", [
    ('import androidx.compose.foundation.clickable', 'import androidx.compose.foundation.selection.selectable'),
    ('import androidx.compose.ui.semantics.contentDescription',
     'import androidx.compose.ui.semantics.contentDescription\nimport androidx.compose.ui.semantics.Role\nimport androidx.compose.ui.semantics.heading'),
    ('modifier = Modifier.weight(1f),', 'modifier = Modifier.weight(1f).semantics { heading() },'),
    ('.clickable(onClick = onSelect)', '.selectable(selected = selected, role = Role.Tab, onClick = onSelect)'),
])])
