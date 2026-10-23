"""Keep bounded evidence on recurrence of the unconfirmed search-fixture timeout."""
from patch_support import apply
apply([('app/src/androidTest/java/com/voidhorizon/browser/SearchSubmissionTest.kt', [('''        compose.waitUntil(30_000) {
            app.tab().url.contains("localhost:8711/cold.html") && !app.tab().loading && app.tab().title.isNotEmpty()
        }
''', '''        try {
            compose.waitUntil(30_000) {
                app.tab().url.contains("localhost:8711/cold.html") && !app.tab().loading && app.tab().title.isNotEmpty()
            }
        } catch (failure: Throwable) {
            // No page address, title text, cookies or personal content in diagnostics.
            compose.runOnIdle {
                android.util.Log.w("VHSearchFixture", "BUG-035: fixture=" +
                    app.tab().url.contains("localhost:8711/cold.html") +
                    " loading=" + app.tab().loading + " titleLength=" + app.tab().title.length +
                    " navigationAllowed=" + app.engine().navigationAllowed +
                    " notice=" + app.tab().notice?.javaClass?.simpleName)
            }
            throw failure
        }
''')])])
