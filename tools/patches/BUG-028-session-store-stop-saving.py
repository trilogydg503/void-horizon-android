"""BUG-028: SessionStore.stopSaving(), so the test harness can put the owner's tabs back last.

Phone 2026-10-13: OwnerSessionGuard wrote the owner's session back at the end of a run,
then a late tab callback (title/location/stop after its own tab.stop() calls) saved the
fixture tab over it. After stopSaving() no save() in this process writes again; pending
writes are drained with awaitWrites() before the guard replaces the file. The app
process ends with the instrumentation run, and the next launch reads the owner's file.
"""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/profile/Sessions.kt", [
    ("    /** Test/diagnostic barrier only; never wait for disk on the UI thread. */\n"
     "    fun awaitWrites() { worker.submit {}.get(5, TimeUnit.SECONDS) }\n",
     "    /** Test/diagnostic barrier only; never wait for disk on the UI thread. */\n"
     "    fun awaitWrites() { worker.submit {}.get(5, TimeUnit.SECONDS) }\n"
     "\n"
     "    /** Test harness only (BUG-028): no further saves in this process; queued writes still finish. */\n"
     "    @Synchronized\n"
     "    fun stopSaving() {\n"
     "        readOnly = true\n"
     "    }\n"),
])])
