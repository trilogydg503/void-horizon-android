"""Wire the system document picker and inert import preview into Bookmarks."""
from patch_support import apply
apply([
    ('app/src/main/java/com/voidhorizon/browser/ui/BookmarksPanel.kt', [
        ('''                    Text(stringResource(R.string.bookmarks_export))
                }
            }
            Text(stringResource(R.string.bookmarks_export_note)''',
         '''                    Text(stringResource(R.string.bookmarks_export))
                }
                BookmarkImportButton(store)
            }
            Text(stringResource(R.string.bookmarks_export_note)'''),
    ]),
    ('app/src/main/res/values/strings.xml', [
        ('</resources>', '''    <string name="bookmarks_import">Import…</string>
    <string name="bookmarks_import_reading">Reading bookmark file…</string>
    <string name="bookmarks_import_invalid">Could not read this file. Choose UTF-8 Netscape bookmark HTML, up to 32 MiB. No bookmarks were changed.</string>
    <string name="bookmarks_import_done">Bookmarks imported and saved.</string>
    <string name="bookmarks_import_failed">Import was not saved. Existing bookmarks were kept. Try again.</string>
    <string name="bookmarks_import_preview">Import bookmarks</string>
    <string name="bookmarks_import_save">Import and save</string>
    <string name="bookmarks_import_counts">Add: %1$d bookmarks, %2$d folders\nSkip: %3$d duplicates, %4$d unsafe entries, %5$d separate-network addresses, %6$d over the limits.</string>
    <string name="bookmarks_import_note">Adds to normal bookmarks; existing entries stay unchanged. Nested folders become one level. Nothing is opened, executed or downloaded. Cancel to keep your bookmarks unchanged.</string>
</resources>'''),
    ]),
])
