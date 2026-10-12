package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class FoundationLaunchTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    @Test
    fun launcherActivityShowsBrandAndHonestShieldState() {
        compose.onNodeWithTag("app_name").assertIsDisplayed()
        compose.onNodeWithTag("shield_status").assertIsDisplayed()
    }

    @Test
    fun debugBuildUsesConfirmedApplicationId() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        assertEquals("com.voidhorizon.browser.debug", context.packageName)
    }

    @Test
    fun scaffoldRequestsNoPermissions() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val info = context.packageManager.getPackageInfo(
            context.packageName,
            android.content.pm.PackageManager.GET_PERMISSIONS,
        )
        val requested = info.requestedPermissions.orEmpty().filterNot { it.endsWith(".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION") }
        assertTrue("unexpected permissions: $requested", requested.isEmpty())
    }
}
