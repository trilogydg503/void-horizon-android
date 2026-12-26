package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import androidx.test.espresso.Espresso
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.notices.NoticesAsset
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Offline licences & notices (Phase 4 preflight): asset integrity and the New Tab panel. */
@RunWith(AndroidJUnit4::class)
class LicencesTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val owned = mutableListOf<BrowserTab>()

    @After
    fun closeOwnedTabs() {
        val tabs = (compose.activity.application as VoidHorizonApp).tabs()
        compose.runOnIdle { owned.filter { it in tabs.tabs }.forEach(tabs::close) }
    }

    @Test
    fun noticesNameEveryShippedLicenceWithItsText() {
        val notices = NoticesAsset.load(context)
        val ids = notices.licences.map { it.id }.toSet()
        assertEquals(setOf("MPL-2.0", "Apache-2.0", "MIT", "GPL-3.0", "CC-BY-SA-3.0", "Android-SDK"), ids)
        notices.components.forEach { assertTrue("${it.name} has unknown licence ${it.licence}", it.licence in ids) }
        notices.licences.forEach { licence ->
            assertTrue("${licence.id} lists no component", notices.componentsFor(licence).isNotEmpty())
            if (licence.id == "Android-SDK") {
                assertEquals(null, licence.textPath)
            } else {
                assertTrue("${licence.id} text is empty", NoticesAsset.text(context, licence).orEmpty().length > 1000)
            }
        }
        val gecko = notices.components.single { it.name == "org.mozilla.geckoview:geckoview-arm64-v8a" }
        assertEquals("MPL-2.0", gecko.licence)
        val geckoSource = gecko.source.orEmpty()
        assertTrue("Gecko source must identify an upstream tag or exact revision",
            Regex("https://github\\.com/mozilla-firefox/firefox/tree/(?:FIREFOX_[A-Za-z0-9_]+|[0-9a-f]{40})/mobile/android/geckoview").matches(geckoSource))
        assertTrue(notices.components.any { it.name == "EasyList" && it.note.orEmpty().contains("The EasyList authors") })
        assertTrue(notices.components.any { it.licence == "GPL-3.0" && it.source.orEmpty().startsWith("https://github.com/") })
    }

    @Test
    fun newTabOpensNoticesAndTheGplText() {
        val tabs = (compose.activity.application as VoidHorizonApp).tabs()
        compose.runOnIdle { tabs.newTab()?.let { owned += it } }
        compose.onNodeWithTag("licences_open").performClick()
        compose.onNodeWithTag("licences_list").assertIsDisplayed()
        // The app's own licence comes first, with the address of its source.
        compose.onNodeWithTag("licences_app").assertIsDisplayed()
        compose.onNodeWithText("GNU General Public License, version 3 or", substring = true).assertIsDisplayed()
        compose.onNode(hasText("https://github.com/trilogydg503/void-horizon-android", substring = true)).assertIsDisplayed()
        snapshot("vh-licences.png")
        compose.onNodeWithTag("licences_list").performScrollToNode(hasTestTag("licence_GPL-3.0"))
        compose.onNodeWithTag("licence_text_GPL-3.0").performClick()
        compose.onNodeWithTag("licence_text").assertIsDisplayed()
        compose.waitUntil(5_000) {
            compose.onAllNodesWithText("GNU GENERAL PUBLIC LICENSE", substring = true).fetchSemanticsNodes().isNotEmpty()
        }
        snapshot("vh-licence-text.png")
        Espresso.pressBack()
        compose.onNodeWithTag("licences_list").performScrollToNode(hasTestTag("licence_Android-SDK"))
        compose.onNodeWithTag("licences_list").performScrollToNode(hasTestTag("licences_close"))
        compose.onNodeWithTag("licences_close").performClick()
        compose.waitUntil(5_000) { compose.onAllNodes(hasTestTag("licences_list")).fetchSemanticsNodes().isEmpty() }
    }

    /** Synthetic notices screen only (no browsing content), for the agent to inspect, then delete. */
    private fun snapshot(name: String) {
        compose.waitForIdle()
        val bitmap = InstrumentationRegistry.getInstrumentation().uiAutomation.takeScreenshot() ?: return
        context.cacheDir.resolve(name).outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it) }
        bitmap.recycle()
    }
}
