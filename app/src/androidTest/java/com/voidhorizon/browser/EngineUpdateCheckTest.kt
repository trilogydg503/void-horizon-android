package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.EngineUpdateState
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Tap-only engine update check on the New Tab panel. Fake answers; one opt-in real request. */
@RunWith(AndroidJUnit4::class)
class EngineUpdateCheckTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val check get() = app.engine().engineUpdate
    private var tab: BrowserTab? = null
    private val requests = mutableListOf<String>()

    private fun metadata(vararg versions: String) = ("<metadata><groupId>org.mozilla.geckoview</groupId>" +
        "<artifactId>geckoview-arm64-v8a</artifactId><versioning><versions>" +
        versions.joinToString("") { "<version>$it</version>" } + "</versions></versioning></metadata>").toByteArray()

    private fun answer(body: ByteArray?) {
        compose.runOnIdle { app.engine().engineUpdateFetcherForTesting { url, done -> requests += url; done(body) } }
    }

    @Before fun newTab() {
        compose.runOnIdle { tab = app.tabs().newTab() }
    }

    @After fun cleanup() {
        compose.runOnIdle {
            app.engine().engineUpdateFetcherForTesting(null)
            tab?.let { app.tabs().close(it) }
        }
    }

    private fun tap() = compose.onNodeWithTag("engine_update_check").performScrollTo().assertIsEnabled().performClick()

    private fun status(id: Int, vararg args: Any) =
        compose.onNodeWithTag("engine_update_status").performScrollTo().assertTextEquals(compose.activity.getString(id, *args))

    @Test fun nothingIsRequestedUntilTheUserTaps() {
        answer(metadata(check.installed))
        compose.onNodeWithTag("engine_version").performScrollTo()
            .assertTextEquals(compose.activity.getString(R.string.engine_version_label, BuildConfig.GECKOVIEW_VERSION))
        compose.waitForIdle()
        assertTrue("No request before a tap", requests.isEmpty())
        compose.onNodeWithTag("engine_update_status").assertDoesNotExist()
        tap()
        status(R.string.engine_update_current)
        assertEquals(listOf("https://maven.mozilla.org/maven2/org/mozilla/geckoview/geckoview-arm64-v8a/maven-metadata.xml"), requests)
        compose.onNodeWithTag("engine_update_advisories").assertDoesNotExist()
    }

    @Test fun newerEngineIsReportedWithAdvisoriesLink() {
        val newer = "999.0.20991231235959"
        answer(metadata(check.installed, newer, "99.0.20220411174855"))
        tap()
        status(R.string.engine_update_available, newer)
        compose.onNodeWithTag("engine_update_advisories").performScrollTo().assertIsDisplayed()
        assertFalse("Checking never navigates by itself", tab!!.started)
        // Synthetic New Tab content only (fake version list); for layout review.
        FailureCapture.capture("engine-update-available", compose, compose.activity)
    }

    @Test fun failuresAreReportedAndNothingChanges() {
        for (body in listOf(null, "<html>captive portal</html>".toByteArray(), metadata("not-a-version"))) {
            answer(body)
            tap()
            status(R.string.engine_update_failed)
        }
        assertFalse(tab!!.started)
    }

    @Test fun timeoutFailsAndALateAnswerIsIgnored() {
        var late: ((ByteArray?) -> Unit)? = null
        compose.runOnIdle { app.engine().engineUpdateFetcherForTesting { _, done -> late = done } }
        tap()
        compose.onNodeWithTag("engine_update_check").assertIsNotEnabled()
        status(R.string.engine_update_checking)
        compose.waitUntil(30_000) { check.state == EngineUpdateState.Failed }
        compose.runOnIdle { late!!(metadata("999.0.20991231235959")) }
        compose.runOnIdle { assertEquals(EngineUpdateState.Failed, check.state) }
        status(R.string.engine_update_failed)
    }

    /** Opt-in (vhRealSites=true): one real anonymous request to maven.mozilla.org. */
    @Test fun realMozillaAnswerIsUnderstood() {
        assumeTrue(InstrumentationRegistry.getArguments().getString("vhRealSites") == "true")
        tap()
        compose.waitUntil(30_000) { check.state != EngineUpdateState.Checking }
        compose.runOnIdle {
            val state = check.state
            assertTrue("Real answer must parse: $state", state == EngineUpdateState.UpToDate || state is EngineUpdateState.Available)
        }
    }
}
