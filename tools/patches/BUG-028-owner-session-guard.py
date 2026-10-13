"""BUG-028: the registered run listener also puts the owner's saved tabs back.

FixtureHistoryCleanup (the one listener in app/build.gradle.kts) now calls
OwnerSessionGuard.snapshot() when the run starts and OwnerSessionGuard.restore()
after the history cleanup when it finishes. A second comma-separated listener was
tried first and never ran: in this setup a comma-separated runner argument keeps only
its first entry (2026-10-13; also seen with `class=`).
"""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt", [
        (" * Registered for every run in app/build.gradle.kts. A run killed midway leaves its\n"
         " * fixture entries; the owner can delete them in the History panel.\n",
         " * It also has OwnerSessionGuard put the owner's saved tabs back (BUG-028).\n"
         " * Registered for every run in app/build.gradle.kts. A run killed midway leaves its\n"
         " * fixture entries; the owner can delete them in the History panel.\n"),
        ("    override fun testRunStarted(description: Description?) {\n"
         "        started = System.currentTimeMillis()\n"
         "    }\n"
         "\n"
         "    override fun testRunFinished(result: Result?) {\n"
         "        removeTestVisits(started)\n"
         "    }\n",
         "    override fun testRunStarted(description: Description?) {\n"
         "        started = System.currentTimeMillis()\n"
         "        OwnerSessionGuard.snapshot()\n"
         "    }\n"
         "\n"
         "    override fun testRunFinished(result: Result?) {\n"
         "        removeTestVisits(started)\n"
         "        OwnerSessionGuard.restore()\n"
         "    }\n"),
    ]),
    ("app/build.gradle.kts", [
        ("        // Tests run in the owner's real profile: remove the history entries a run's fixture visits create.\n",
         "        // Tests run in the owner's real profile: remove the history entries a run's fixture visits create\n"
         "        // and put the owner's saved tabs back (BUG-028). One listener only: a comma-separated value\n"
         "        // keeps just its first entry in this setup.\n"),
    ]),
])
