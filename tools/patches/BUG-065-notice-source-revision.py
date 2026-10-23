"""A verified exact Git revision is also a valid notice source identity."""
from patch_support import apply
apply([('app/src/androidTest/java/com/voidhorizon/browser/LicencesTest.kt', [('''        assertTrue(gecko.source.orEmpty().startsWith("https://github.com/mozilla-firefox/firefox/tree/FIREFOX_"))''', '''        val geckoSource = gecko.source.orEmpty()
        assertTrue("Gecko source must identify an upstream tag or exact revision",
            Regex("https://github\\\\.com/mozilla-firefox/firefox/tree/(?:FIREFOX_[A-Za-z0-9_]+|[0-9a-f]{40})/mobile/android/geckoview").matches(geckoSource))''')])])
