package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.LoadFailure
import com.voidhorizon.browser.browser.PasteAndGo
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Paste and go on the phone, without touching the real clipboard: the tab receives the text the menu
 * would read. Port 8719 is never mapped or listened on (as in LoadErrorTest), so the load is refused
 * locally and no fixture server or outside network is used. The toolbar item itself is an owner check.
 */
@RunWith(AndroidJUnit4::class)
class PasteAndGoPhoneTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp

    @Test
    fun aWrappedLinkJoinsUpAndLoadsLikeTypedInput() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        var submitted = false
        compose.runOnIdle { submitted = app.tab().pasteAndGo("  localhost:8719/paste\n  -and-go?x=1 \n") }
        assertTrue(submitted)
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().notice is TabNotice.LoadFailed }
        assertEquals(LoadFailure.CONNECTION, (app.tab().notice as TabNotice.LoadFailed).kind)
        // Same address rules as typing: a bare localhost address opens over HTTP.
        assertEquals("http://localhost:8719/paste-and-go?x=1", app.tab().url)
        compose.runOnIdle { app.tab().dismissNotice() }
    }

    @Test
    fun tooLongTextIsRefusedAndEmptyTextDoesNothing() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle {
            val before = app.tab().url
            assertFalse(app.tab().pasteAndGo("x".repeat(PasteAndGo.LIMIT + 1)))
            assertEquals(TabNotice.PasteTooLong, app.tab().notice)
            app.tab().dismissNotice()
            assertFalse(app.tab().pasteAndGo(" \n "))
            assertNull(app.tab().notice)
            assertEquals(before, app.tab().url)
        }
    }
}
