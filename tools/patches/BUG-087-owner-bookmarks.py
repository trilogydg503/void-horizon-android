"""Isolate owner bookmarks and their migration backup before any test Activity."""
from patch_support import apply, ROOT
text = (ROOT / 'app/src/main/java/com/voidhorizon/browser/profile/Bookmarks.kt').read_text(encoding='utf-8')
save_hunks = [('    private fun save() {', '    private fun save() {\n        if (savingStopped) return')]
# Slice 6b subsequently gives the same guarded writer snapshot arguments and a Boolean result.
if '    fun import(plan: BookmarkImport.Plan): Boolean {' in text:
    final = '    private fun save(saved: List<Bookmark> = bookmarks.toList(), groups: List<BookmarkFolder> = folders.toList()): Boolean {\n        if (savingStopped) return false'
    if text.count(final) != 1 or '    private fun save() {' in text:
        raise SystemExit('ABORT: unexpected Slice 6b writer guard')
    save_hunks = []
apply([
    ('app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt', [
        ('        OwnerFilterChoiceGuard.restore()', '        OwnerFilterChoiceGuard.restore()\n        OwnerBookmarkGuard.restore()'),
    ]),
    ('app/src/main/java/com/voidhorizon/browser/profile/Bookmarks.kt', [
        ('    private var readOnly = false', '    private var readOnly = false\n    private var savingStopped = false\n    /** Test-run restoration prevents late callbacks from overwriting restored owner bytes. */\n    fun stopSaving() { savingStopped = true }'),
    ] + save_hunks),
])
