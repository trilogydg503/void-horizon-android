"""YouTube Y2 tests: the BUG-085 run guard also keeps the owner's "Remove YouTube video ads"
choice, and full phone runs audit YouTubeVideoAdsTest (27th audit, fixture server log).

Recovery copies written before this change have four fields. The YouTube key did not exist
then, so they are read as "absent", which restores exactly what the owner had.
"""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/OwnerFilterChoiceGuard.kt", [
        ("/** BUG-085: deterministic suite configuration; retain the owner's two choice keys across interrupted runs. */\n",
         "/**\n"
         " * BUG-085: deterministic suite configuration; retain the owner's choice keys (level, lists and,\n"
         " * since YouTube Y2, \"Remove YouTube video ads\") across interrupted runs.\n"
         " */\n"),
        ("    private fun validate(data: JSONObject): JSONObject {\n"
         "        check(data.length() == 4)\n"
         "        check(data.opt(\"hasStrict\") is Boolean && data.opt(\"hasSelection\") is Boolean)\n"
         "        check(data.opt(\"strict\") is Boolean && data.opt(\"selection\") is String)\n",
         "    private fun validate(data: JSONObject): JSONObject {\n"
         "        // Copies from before YouTube Y2 have four fields; the YouTube key could not exist then.\n"
         "        if (data.length() == 4 && !data.has(\"hasYouTubeAds\")) data.put(\"hasYouTubeAds\", false).put(\"youtubeAds\", true)\n"
         "        check(data.length() == 6)\n"
         "        check(data.opt(\"hasStrict\") is Boolean && data.opt(\"hasSelection\") is Boolean && data.opt(\"hasYouTubeAds\") is Boolean)\n"
         "        check(data.opt(\"strict\") is Boolean && data.opt(\"selection\") is String && data.opt(\"youtubeAds\") is Boolean)\n"),
        ("                .put(\"selection\", prefs.getString(\"listSelection\", \"\")!!))\n",
         "                .put(\"selection\", prefs.getString(\"listSelection\", \"\")!!)\n"
         "                .put(\"hasYouTubeAds\", prefs.contains(\"youtubeAds\"))\n"
         "                .put(\"youtubeAds\", prefs.getBoolean(\"youtubeAds\", true)))\n"),
        ("        check(prefs.edit().putBoolean(\"strict\", false).remove(\"listSelection\").commit())\n",
         "        check(prefs.edit().putBoolean(\"strict\", false).remove(\"listSelection\").remove(\"youtubeAds\").commit())\n"),
        ("        if (data.getBoolean(\"hasSelection\")) edit.putString(\"listSelection\", data.getString(\"selection\")) else edit.remove(\"listSelection\")\n"
         "        check(edit.commit()) { \"Could not restore filter choices; recovery copy retained\" }\n"
         "        check(prefs.contains(\"strict\") == data.getBoolean(\"hasStrict\") && prefs.contains(\"listSelection\") == data.getBoolean(\"hasSelection\"))\n",
         "        if (data.getBoolean(\"hasSelection\")) edit.putString(\"listSelection\", data.getString(\"selection\")) else edit.remove(\"listSelection\")\n"
         "        if (data.getBoolean(\"hasYouTubeAds\")) edit.putBoolean(\"youtubeAds\", data.getBoolean(\"youtubeAds\")) else edit.remove(\"youtubeAds\")\n"
         "        check(edit.commit()) { \"Could not restore filter choices; recovery copy retained\" }\n"
         "        check(prefs.contains(\"strict\") == data.getBoolean(\"hasStrict\") && prefs.contains(\"listSelection\") == data.getBoolean(\"hasSelection\"))\n"
         "        check(prefs.contains(\"youtubeAds\") == data.getBoolean(\"hasYouTubeAds\"))\n"
         "        check(!data.getBoolean(\"hasYouTubeAds\") || prefs.getBoolean(\"youtubeAds\", true) == data.getBoolean(\"youtubeAds\"))\n"),
    ]),
    ("tools/release/run_phone_suite.py", [
        ("'third_party_cookies','request_inspector','image_actions')",
         "'third_party_cookies','request_inspector','image_actions','youtube_video_ads')"),
    ]),
])
