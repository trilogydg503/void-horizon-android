package com.voidhorizon.browser

import android.app.Activity
import android.os.Bundle
import androidx.test.runner.AndroidJUnitRunner
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.nio.file.Files

/** Filesystem-only preflight before JUnit can start an Activity or touch owner bookmarks. */
class ProfileSafeRunner : AndroidJUnitRunner() {
    override fun onStart() {
        try {
            if (InstrumentationRegistry.getArguments().getString("vhBookmarkGuardProbe") == "refuse") {
                // Only this unique synthetic directory is fault-injected; never an owner recovery file.
                val probe = Files.createTempDirectory(targetContext.cacheDir.toPath(), "vh-guard-probe-").toFile()
                try {
                    File(probe, "bookmarks.json").writeText("synthetic owner bytes")
                    val bad = File(probe, "copy.bin").apply { writeText("incomplete synthetic copy") }
                    BookmarkFilesGuard(probe, bad).snapshot()
                    error("Corrupt probe unexpectedly accepted")
                } finally { probe.deleteRecursively() }
            }
            // The Application keeps engine/profile stores lazy; this accesses only fixed files.
            OwnerCopies.migrateLegacy(targetContext)
            val leftover = InstrumentationRegistry.getArguments().getString("vhBookmarkGuardLeftover")
                ?.takeIf { it == "restore" || it == "keep-current" }
            OwnerBookmarkGuard.snapshot(leftover)
        } catch (e: Exception) {
            val detail = if (e !is BookmarkLeftoverException) "" else "an interrupted run left a bookmark copy " +
                "that differs from the current bookmark files; choose with tools/release/resolve_bookmark_guard.py; "
            finish(Activity.RESULT_CANCELED, Bundle().apply {
                putString("stream", "REFUSED: bookmark isolation failed; ${detail}recovery files retained. No tests started.\n")
            })
            return
        }
        super.onStart()
    }
}
