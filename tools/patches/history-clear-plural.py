"""Clear-history confirmation counts entries with a plural ("1 entry", "3 entries"); lint PluralsCandidate."""
from patch_support import apply

apply([
    ("app/src/main/res/values/strings.xml", [
        ("    <string name=\"history_clear_text\">Removes all %1$d entries from this phone. Bookmarks, open tabs, cookies and site data are kept.</string>\n",
         "    <plurals name=\"history_clear_text\">\n"
         "        <item quantity=\"one\">Removes %1$d entry from this phone. Bookmarks, open tabs, cookies and site data are kept.</item>\n"
         "        <item quantity=\"other\">Removes all %1$d entries from this phone. Bookmarks, open tabs, cookies and site data are kept.</item>\n"
         "    </plurals>\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/HistoryPanel.kt", [
        ("        text = { Text(stringResource(R.string.history_clear_text, count)) },\n",
         "        text = { Text(pluralStringResource(R.plurals.history_clear_text, count, count)) },\n"),
        ("import androidx.compose.ui.res.stringResource\n",
         "import androidx.compose.ui.res.pluralStringResource\nimport androidx.compose.ui.res.stringResource\n"),
    ]),
])
