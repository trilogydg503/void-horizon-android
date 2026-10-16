"""BUG-053: connected runs must not restore/load the owner's saved tabs or keep example.com visits.

OwnerSessionGuard now sets the owner's session.json aside at run start (durable, verified copy
in cache) so the run's first Activity starts on a blank tab, and restores the exact bytes at run
end without creating the engine. FixtureHistoryCleanup also removes the opt-in real-site test's
example.com visits made during the run.
"""
from patch_support import apply

GUARD = "app/src/androidTest/java/com/voidhorizon/browser/OwnerSessionGuard.kt"
CLEANUP = "app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt"
APP = "app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt"

apply([
    (GUARD, [
        (
            " * [snapshot] copies the saved session file's bytes when the run starts, without creating\n"
            " * the app's TabManager (which would start loading the owner's page). [restore] stops all\n"
            " * session saving in this process (SessionStore.stopSaving), drains queued writes and\n"
            " * writes the copy back atomically, so the next launch restores the owner's own tabs.\n"
            " * The tests run inside the app process, which ends with the run. A run killed midway\n"
            " * leaves the tests' tabs; its copy stays in `cache/vh-owner-session.json` and the next\n"
            " * completed run restores that copy.\n",
            " * [snapshot] copies the saved session file's bytes when the run starts, without creating\n"
            " * the app's TabManager, then sets the file aside (BUG-053): otherwise the run's first\n"
            " * Activity restored the owner's tabs and loaded the selected page for real, with the\n"
            " * owner's cookies and a History visit. [restore] stops all session saving in this process\n"
            " * (SessionStore.stopSaving), drains queued writes and writes the copy back atomically, so\n"
            " * the next launch restores the owner's own tabs. It never creates the engine.\n"
            " * The tests run inside the app process, which ends with the run. A run killed midway\n"
            " * leaves the tests' tabs (or none); its copy stays in `cache/vh-owner-session.json` and\n"
            " * the next completed run restores that copy.\n",
        ),
        (
            "            Log.w(TAG, \"snapshot: previous run did not finish; keeping its copy (${original?.size} bytes)\")\n"
            "            return\n"
            "        }\n"
            "        original = if (sessionFile.isFile) sessionFile.readBytes() else null\n"
            "        original?.let { bytes -> backup.writeBytes(bytes) }\n"
            "        Log.i(TAG, \"snapshot: ${original?.size ?: \"no\"} bytes\")\n"
            "    }\n",
            "            Log.w(TAG, \"snapshot: previous run did not finish; keeping its copy (${original?.size} bytes)\")\n"
            "        } else {\n"
            "            original = if (sessionFile.isFile) sessionFile.readBytes() else null\n"
            "            original?.let { bytes ->\n"
            "                backup.outputStream().use { output ->\n"
            "                    output.write(bytes)\n"
            "                    output.fd.sync()\n"
            "                }\n"
            "            }\n"
            "            Log.i(TAG, \"snapshot: ${original?.size ?: \"no\"} bytes\")\n"
            "        }\n"
            "        // BUG-053: set the owner's tabs aside only once the copy is verified on disk.\n"
            "        val kept = original?.let { bytes -> backup.isFile && backup.readBytes().contentEquals(bytes) } ?: true\n"
            "        if (!kept) {\n"
            "            Log.e(TAG, \"snapshot: copy not verified; owner's saved tabs left in place\")\n"
            "        } else if (sessionFile.isFile && !sessionFile.delete()) {\n"
            "            Log.e(TAG, \"snapshot: could not set the owner's saved tabs aside\")\n"
            "        }\n"
            "    }\n",
        ),
        (
            "        instrumentation.runOnMainSync {\n"
            "            app.media().stop()\n"
            "            // Late tab callbacks must not save the tests' tabs over the owner's (seen on the phone).\n"
            "            store = app.tabs().sessionStore?.also { it.stopSaving() }\n"
            "        }\n",
            "        instrumentation.runOnMainSync {\n"
            "            app.mediaOrNull()?.stop()\n"
            "            // Late tab callbacks must not save the tests' tabs over the owner's (seen on the phone).\n"
            "            store = app.tabsOrNull()?.sessionStore?.also { it.stopSaving() }\n"
            "        }\n",
        ),
    ]),
    (CLEANUP, [
        (
            " * could have created: visited since the run started AND on a test-only address\n"
            " * (fixture hosts, the reserved example host, the search test's fixed query).\n",
            " * could have created: visited since the run started AND on a test-only address\n"
            " * (fixture hosts, the reserved example hosts, the search test's fixed query).\n",
        ),
        (
            "        private val fixtureHosts = setOf(\"localhost\", \"127.0.0.1\", \"a.example.com\",\n",
            "        // example.com: the opt-in vhRealSites test's normal tab (BUG-053).\n"
            "        private val fixtureHosts = setOf(\"localhost\", \"127.0.0.1\", \"a.example.com\", \"example.com\",\n",
        ),
    ]),
    (APP, [
        (
            "    @MainThread\n"
            "    fun tabs(): TabManager = tabs ?: TabManager(",
            "    /** For test tooling: never creates the tab manager (or the engine). */\n"
            "    @MainThread\n"
            "    fun tabsOrNull(): TabManager? = tabs\n"
            "\n"
            "    @MainThread\n"
            "    fun tabs(): TabManager = tabs ?: TabManager(",
        ),
    ]),
])
