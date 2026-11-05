"""Re-arm the Save-as expiry timer when it lands before the limit's clock reaches the deadline."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/download/SaveAsGate.kt", [
        ("    /** Drops the current choice when [which] matches it (the private session ended). */\n",
         "    /** Time left on the open choice, or null when none is open. */\n"
         "    fun remainingMs(now: Long): Long? = open?.let { it.deadline - now }\n"
         "\n"
         "    /** Drops the current choice when [which] matches it (the private session ended). */\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/download/DownloadController.kt", [
        ("    /** The accepted offer whose save-as picker is open (or about to open). */\n",
         "    private val expiryCheck = object : Runnable {\n"
         "        override fun run() {\n"
         "            val now = SystemClock.elapsedRealtime()\n"
         "            checkExpiry(now)\n"
         "            // BUG-107: the delay and the limit use different clocks, so this can land 1 ms early.\n"
         "            saveAs.remainingMs(now)?.let { main.postDelayed(this, it) }\n"
         "        }\n"
         "    }\n"
         "\n"
         "    /** The accepted offer whose save-as picker is open (or about to open). */\n"),
        ("        main.postDelayed({ checkExpiry() }, limit)\n",
         "        main.removeCallbacks(expiryCheck)\n"
         "        main.postDelayed(expiryCheck, limit)\n"),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/download/SaveAsGateTest.kt", [
        ("    private val gate = SaveAsGate<String> { 1_000L }\n",
         "    private val gate = SaveAsGate<String> { 1_000L }\n"
         "\n"
         "    @Test\n"
         "    fun bug107TimeLeftTellsATimerThatLandedEarlyToWait() {\n"
         "        assertNull(gate.remainingMs(now = 0))\n"
         "        gate.start(\"a\", now = 0)\n"
         "        assertEquals(1L, gate.remainingMs(now = 999))\n"
         "        assertNull(gate.expire(now = 999))\n"
         "        assertEquals(\"a\", gate.expire(now = 1_000))\n"
         "        assertNull(gate.remainingMs(now = 1_000))\n"
         "    }\n"),
    ]),
])
