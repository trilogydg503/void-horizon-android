"""Owner request 2026-10-23: secondary tools behind Tools ▾ in portrait too, like landscape.

The BUG-056 compact row (Shield status + Tools ▾) becomes the only layout, Tools also lists
Shield details, and phone tests open Tools before tapping a tool. The toggle's test tag loses
its landscape prefix. Some test anchors repeat, so every hunk states its exact expected count.
"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UI = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
TESTS = "app/src/androidTest/java/com/voidhorizon/browser/"

# (path, [(old, new, count)])
PATCHES = [
    (UI, [
        ('''            // Short, wide windows need reading space, including resizable landscape windows.
            val compactChrome = maxWidth >= 480.dp && maxWidth > maxHeight && maxHeight < 480.dp
            var toolsExpanded by remember(compactChrome) { mutableStateOf(false) }
            BackHandler(enabled = !tab.fullScreen && !tab.find.open && compactChrome && toolsExpanded) {
''', '''            // Secondary tools start collapsed in every orientation, so the page keeps the space.
            var toolsExpanded by remember { mutableStateOf(false) }
            BackHandler(enabled = !tab.fullScreen && !tab.find.open && toolsExpanded) {
''', 1),
        ('''                        ShieldStrip(engine, tab, compactChrome, toolsExpanded) { toolsExpanded = !toolsExpanded }
                        if (!compactChrome || toolsExpanded) {
''', '''                        ShieldStrip(engine, tab, toolsExpanded) { toolsExpanded = !toolsExpanded }
                        if (toolsExpanded) {
''', 1),
        ('''    tab: BrowserTab,
    compact: Boolean,
    toolsExpanded: Boolean,
''', '''    tab: BrowserTab,
    toolsExpanded: Boolean,
''', 1),
        ('''    if (panel) ShieldPanel(engine, tab) { panel = false }
''', '''    if (panel) ShieldPanel(engine, tab) { panel = false }
    val openPanel = { keyboard?.hide(); focus.clearFocus(force = true); panel = true }
''', 1),
        ('''            .padding(horizontal = if (compact) 4.dp else 16.dp, vertical = if (compact) 0.dp else 8.dp),
    ) {
        if (compact) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                TextButton(
                    onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },
                    modifier = Modifier.weight(1f).testTag("shield_panel_open"),
                ) {
                    Text(text, color = color, style = MaterialTheme.typography.bodySmall,
                        maxLines = 1, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.testTag("shield_status"))
                }
                TextButton(onClick = onToggleTools, modifier = Modifier.testTag("landscape_tools_toggle")) {
                    Text(stringResource(if (toolsExpanded) R.string.browser_tools_hide else R.string.browser_tools_show))
                }
            }
        } else {
            Text(
                text = text,
                style = MaterialTheme.typography.bodySmall,
                color = color,
                modifier = Modifier.testTag("shield_status"),
            )
        }
''', '''            .padding(horizontal = 4.dp),
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = openPanel, modifier = Modifier.weight(1f).testTag("shield_panel_open")) {
                // A failure reason stays readable; the normal states fit one line.
                Text(text, color = color, style = MaterialTheme.typography.bodySmall,
                    maxLines = if (status is ShieldStatus.Failed) 3 else 1, overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.testTag("shield_status"))
            }
            TextButton(onClick = onToggleTools, modifier = Modifier.testTag("tools_toggle")) {
                Text(stringResource(if (toolsExpanded) R.string.browser_tools_hide else R.string.browser_tools_show))
            }
        }
''', 1),
        ('''        if (!compact) {
            TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },
                modifier = Modifier.testTag("shield_panel_open")) { Text(stringResource(R.string.shield_details)) }
        }
''', '''        // Tools lists Shield details too; tapping the status above opens the same panel.
        if (toolsExpanded) {
            TextButton(onClick = openPanel, modifier = Modifier.testTag("tools_shield_details")) {
                Text(stringResource(R.string.shield_details))
            }
        }
''', 1),
    ]),
    (TESTS + "LandscapeLayoutTest.kt", [
        ('"landscape_tools_toggle"', '"tools_toggle"', 8),
    ]),
    (TESTS + "AccessibilityLayoutTest.kt", [
        ('''        for (tag in listOf("search_settings", "bookmark_toggle", "bookmarks_open", "history_open",
            "permissions_open", "find_open", "downloads_open")) {
            val node''', '''        compose.onNodeWithTag("tools_toggle").performScrollTo().performClick()
        for (tag in listOf("search_settings", "bookmark_toggle", "bookmarks_open", "history_open",
            "permissions_open", "find_open", "downloads_open")) {
            val node''', 1),
    ]),
    (TESTS + "BookmarksTest.kt", [
        ('compose.onNodeWithTag("bookmark_toggle").performClick()', 'compose.openTool("bookmark_toggle")', 2),
        ('compose.onNodeWithTag("bookmarks_open").performClick()', 'compose.openTool("bookmarks_open")', 1),
    ]),
    (TESTS + "DownloadManagerTest.kt", [
        ('compose.onNodeWithTag("downloads_open").performClick()', 'compose.openTool("downloads_open")', 5),
    ]),
    (TESTS + "FindInPageTest.kt", [
        ('compose.onNodeWithTag("find_open").performClick()', 'compose.openTool("find_open")', 1),
    ]),
    (TESTS + "HistoryTest.kt", [
        ('compose.onNodeWithTag("history_open").performClick()', 'compose.openTool("history_open")', 2),
    ]),
    (TESTS + "CapturePermissionsTest.kt", [
        ('compose.onNodeWithTag("permissions_open").performClick()', 'compose.openTool("permissions_open")', 1),
    ]),
    (TESTS + "PerformanceBaselineTest.kt", [
        ('compose.onNodeWithTag("find_open").performClick()', 'compose.openTool("find_open")', 1),
        ('compose.onNodeWithTag("downloads_open").performClick()', 'compose.openTool("downloads_open")', 1),
    ]),
    (TESTS + "SearchSubmissionTest.kt", [
        ('compose.onNodeWithTag("search_settings").performClick()', 'compose.openTool("search_settings")', 2),
    ]),
    # The status text now sits inside the merged status button; address it in the unmerged tree.
    (TESTS + "FoundationLaunchTest.kt", [
        ('compose.onNodeWithTag("shield_status").assertIsDisplayed()',
         'compose.onNodeWithTag("shield_status", useUnmergedTree = true).assertIsDisplayed()', 1),
    ]),
    (TESTS + "PrivateTabsTest.kt", [
        ('''        compose.onNodeWithTag("bookmark_toggle").assertIsNotEnabled()
''', '''        compose.showTools()
        compose.onNodeWithTag("bookmark_toggle").assertIsNotEnabled()
''', 1),
    ]),
]


def state(text, old, new, count):
    # Either text may contain the other (insertions); count only free occurrences.
    if text.count(new) == count and text.count(old) == count * new.count(old):
        return "applied"
    if text.count(old) == count and text.count(new) == count * old.count(new):
        return "pending"
    raise SystemExit(f"ABORT: unexpected anchor counts old={text.count(old)} new={text.count(new)}, "
                     f"expected {count}: {old.splitlines()[0].strip()[:70]}")


def main():
    plans, states = [], []
    for relative, hunks in PATCHES:
        path = ROOT / relative
        original = path.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in original else "\n"
        text = original
        for old, new, count in hunks:
            old, new = old.replace("\n", nl), new.replace("\n", nl)
            current = state(original, old, new, count)
            states.append(current)
            if current == "pending":
                text = text.replace(old, new)
            if state(text, old, new, count) != "applied":
                raise SystemExit(f"ABORT {relative}: after-state validation failed")
        plans.append((path, original, text))
    if len(set(states)) != 1:
        raise SystemExit("ABORT: mixed applied/pending states; nothing written")
    if states[0] == "applied":
        print(f"Already applied; {len(plans)} targets verified, no writes")
        return
    staged = []
    try:
        for path, _, text in plans:
            fd, temp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
            staged.append((path, temp))
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as output:
                output.write(text)
        for path, temp in staged:
            os.replace(temp, path)
            print(f"Patched {path.relative_to(ROOT)}")
    except OSError as error:
        raise SystemExit(f"WRITE FAILED (some replacements may have completed): {error}")
    finally:
        for _, temp in staged:
            if os.path.exists(temp):
                os.remove(temp)


if __name__ == "__main__":
    sys.exit(main())
