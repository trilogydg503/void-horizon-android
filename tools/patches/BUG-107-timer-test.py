"""Phone regression test: the Save-as limit must fire even when its timer lands 1 ms early."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/SaveAsDownloadsTest.kt", [
        ("import org.junit.After\n",
         "import java.io.ByteArrayInputStream\n"
         "import org.junit.After\n"),
        ("import org.junit.runner.RunWith\n",
         "import org.junit.runner.RunWith\n"
         "import org.mozilla.geckoview.WebResponse\n"),
        ("    @Test\n"
         "    fun privateTabFollowsTheSwitchAndRemembersNothing() {\n",
         "    @Test\n"
         "    fun bug107TheLimitFiresWhenItsTimerLandsAMillisecondEarly() {\n"
         "        // Measured on the Pixel 9a: about 1 timer in 22 fired before elapsedRealtime reached its delay.\n"
         "        compose.runOnIdle {\n"
         "            downloads.settings.enableAskWhere(true)\n"
         "            downloads.pickerLimitMsForTesting = 7\n"
         "        }\n"
         "        repeat(150) { round ->\n"
         "            compose.runOnIdle {\n"
         "                val response = WebResponse.Builder(\"https://example.com/limit$round.bin\").statusCode(200)\n"
         "                    .body(ByteArrayInputStream(ByteArray(1))).build()\n"
         "                assertTrue(downloads.offer(response, isPrivate = true))\n"
         "                downloads.accept()\n"
         "            }\n"
         "            compose.waitUntil(timeoutMillis = 2_000) { downloads.choosing == null }\n"
         "        }\n"
         "    }\n"
         "\n"
         "    @Test\n"
         "    fun privateTabFollowsTheSwitchAndRemembersNothing() {\n"),
    ]),
])
