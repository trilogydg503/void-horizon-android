package com.voidhorizon.browser

import org.junit.runner.Result
import org.junit.runner.notification.RunListener

/** Staged session tests own their session recovery; this listener restores only bookmarks. */
class BookmarkGuardCleanup : RunListener() {
    override fun testRunFinished(result: Result?) = OwnerBookmarkGuard.restore()
}
