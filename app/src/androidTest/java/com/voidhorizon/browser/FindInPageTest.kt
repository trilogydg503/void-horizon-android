package com.voidhorizon.browser

import android.os.SystemClock
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.FindInPage
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Find in page against tools/fixtures/find_fixtures.py (known "zephyr" counts, two frames). */
@RunWith(AndroidJUnit4::class)
class FindInPageTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() { compose.runOnIdle { owned.toList().forEach { app.tabs().close(it) } } }

    private fun load(run: String, privateMode: Boolean = false): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("localhost:8711/find.html?run=$run") } }
        compose.waitUntil(20_000) { tab.title == "find ready" && !tab.loading }
        return tab
    }

    private fun matches(tab: BrowserTab): FindInPage.Matches {
        compose.waitUntil(10_000) { tab.find.matches != null }
        return tab.find.matches!!
    }

    private fun typeQuery(tab: BrowserTab, text: String) {
        compose.onNodeWithTag("find_open").performClick()
        compose.waitUntil(5_000) { tab.find.open }
        compose.onNodeWithTag("find_field").performTextInput(text)
    }

    @Test fun countsMatchesInThePageAndItsFramesStepsWrapsAndMatchesCase() {
        val tab = load("findcount")
        typeQuery(tab, "zephyr")
        val first = matches(tab)
        assertEquals("Main document 5 + same-origin frame 1 + cross-origin frame 1", 7, first.total)
        compose.onNodeWithTag("find_count").assertTextEquals("${first.current} of 7")
        val seen = mutableListOf(first.current)
        repeat(7) {
            compose.onNodeWithTag("find_next").performClick()
            seen += matches(tab).current
        }
        assertEquals("Next visits every match once, then wraps", (1..7).toSet(), seen.toSet())
        compose.onNodeWithTag("find_previous").performClick()
        val back = matches(tab).current
        assertEquals(if (seen.last() == 1) 7 else seen.last() - 1, back)
        compose.onNodeWithTag("find_match_case").performClick()
        assertEquals("Match case: main 4 + frames 2", 6, matches(tab).total)
    }

    @Test fun noMatchesBoundedQueryAndPrivateTabs() {
        val tab = load("findnone")
        typeQuery(tab, "qwxzzyv")
        assertEquals(0, matches(tab).total)
        compose.onNodeWithTag("find_count").assertTextEquals("No matches")
        compose.runOnIdle { tab.find.search("x".repeat(1_000)) }
        assertEquals(FindInPage.MAX_QUERY, compose.runOnIdle { tab.find.query.length })

        val private = load("findprivate", privateMode = true)
        typeQuery(private, "zephyr")
        assertEquals(7, matches(private).total)
    }

    @Test fun closesOnBackReloadAndTabSwitchWithoutLeavingThePage() {
        val tab = load("findclose")
        typeQuery(tab, "zephyr")
        matches(tab)
        // Back closes the bar first; the page stays.
        compose.runOnIdle { compose.activity.onBackPressedDispatcher.onBackPressed() }
        compose.waitUntil(5_000) { !tab.find.open }
        assertTrue(tab.url.contains("run=findclose"))
        assertNull(tab.find.matches)

        typeQuery(tab, "zephyr")
        matches(tab)
        compose.runOnIdle { tab.reload() }
        compose.waitUntil(10_000) { !tab.find.open }
        compose.waitUntil(20_000) { tab.title == "find ready" && !tab.loading }

        typeQuery(tab, "zephyr")
        matches(tab)
        val other = compose.runOnIdle { app.tabs().newTab()!!.also { owned += it } }
        assertFalse("Switching tabs closes find in the previous tab", compose.runOnIdle { tab.find.open })
        compose.runOnIdle { app.tabs().select(tab) }
        assertFalse(compose.runOnIdle { tab.find.open || other.find.open })
    }

    @Test fun aResultAfterCloseIsIgnored() {
        val tab = load("findlate")
        compose.runOnIdle {
            tab.find.show()
            tab.find.search("zephyr")
            tab.find.close()
        }
        SystemClock.sleep(1_500)
        compose.runOnIdle {
            assertFalse(tab.find.open)
            assertNull(tab.find.matches)
            assertEquals("", tab.find.query)
        }
    }
}
