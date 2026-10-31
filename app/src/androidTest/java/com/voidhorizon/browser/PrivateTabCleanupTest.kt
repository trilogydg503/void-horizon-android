package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.FixMethodOrder
import org.junit.Rule
import org.junit.Test
import org.junit.runner.Description
import org.junit.runner.JUnitCore
import org.junit.runner.RunWith
import org.junit.runner.notification.RunListener
import org.junit.runners.MethodSorters

/** BUG-092: an actual failed JUnit test must not poison the next test's selected tab. */
@RunWith(AndroidJUnit4::class)
class PrivateTabCleanupTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    @Test fun failedTestClosesPrivateTabsBeforeTheNextTestStarts() {
        val cleanup = FixtureHistoryCleanup()
        val junit = JUnitCore()
        // Exercise only the per-test callback; outer instrumentation owns the profile guards.
        junit.addListener(object : RunListener() {
            override fun testFinished(description: Description?) = cleanup.testFinished(description)
        })
        val result = junit.run(FailingPrivateFixture::class.java)
        assertEquals(2, result.runCount)
        assertEquals(1, result.failureCount)
        assertEquals("intentional BUG-092 fixture failure", result.failures.single().message)
    }

    @FixMethodOrder(MethodSorters.NAME_ASCENDING)
    class FailingPrivateFixture {
        private val instrumentation get() = InstrumentationRegistry.getInstrumentation()
        private val app get() = instrumentation.targetContext.applicationContext as VoidHorizonApp

        @Test fun a_openPrivateTabsThenFail() {
            instrumentation.runOnMainSync {
                checkNotNull(app.tabs().newTab(privateMode = true))
                checkNotNull(app.tabs().newTab(privateMode = true))
                assertTrue(app.tab().isPrivate)
            }
            fail("intentional BUG-092 fixture failure")
        }

        @Test fun b_nextTestHasNoPrivateTabs() {
            instrumentation.runOnMainSync {
                assertTrue(app.tabs().tabs.none { it.isPrivate })
                assertFalse(app.tab().isPrivate)
            }
        }
    }
}
