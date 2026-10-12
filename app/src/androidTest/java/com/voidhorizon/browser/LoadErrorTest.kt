package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.LoadFailure
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * BUG-015: a failed top-level load shows a trusted notice with Retry instead of
 * a blank page. Port 8719 is never mapped or listened on by the project, so the
 * phone's own localhost refuses it; no fixture server or outside network is used.
 */
@RunWith(AndroidJUnit4::class)
class LoadErrorTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp

    private fun awaitFailure(): TabNotice.LoadFailed {
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().notice is TabNotice.LoadFailed }
        return app.tab().notice as TabNotice.LoadFailed
    }

    @Test
    fun bug015RefusedConnectionShowsRetryNoticeAndRetryRequestsAgain() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8719/bug015") }
        assertEquals(LoadFailure.CONNECTION, awaitFailure().kind)
        compose.onNodeWithTag("notice").assertIsDisplayed()
        compose.onNodeWithTag("notice_retry").assertIsDisplayed().performClick()
        // Retry clears the notice and requests the same address, which fails the same way again.
        assertEquals(LoadFailure.CONNECTION, awaitFailure().kind)
        assertEquals("http://localhost:8719/bug015", app.tab().url)
        compose.runOnIdle { app.tab().dismissNotice() }
    }
}
