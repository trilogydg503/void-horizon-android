"""Instrumented runs: no automatic (live) list check during a run, so a real
easylist.to update can never swap the engine under a fixture test. Fixture-channel
updates are reset by FilterUpdateTest itself before and after each test."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt", [
    ("import com.voidhorizon.browser.profile.HistoryStore\n",
     "import com.voidhorizon.browser.profile.HistoryStore\n"
     "import com.voidhorizon.browser.shield.FilterUpdater\n"),
    ("        started = System.currentTimeMillis()\n"
     "        OwnerSessionGuard.snapshot()\n",
     "        started = System.currentTimeMillis()\n"
     "        // Before any activity starts: the run never triggers an automatic easylist.to check.\n"
     "        FilterUpdater.automaticSuspended = true\n"
     "        OwnerSessionGuard.snapshot()\n"),
])])
