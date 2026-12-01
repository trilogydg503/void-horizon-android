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
    fun launcherActivityShowsAddressBarAndHonestShieldState() {
        compose.onNodeWithTag("address_bar").assertIsDisplayed()
        compose.onNodeWithTag("shield_status", useUnmergedTree = true).assertIsDisplayed()
        // Tests share one Application/tab: the New Tab panel shows only until a page is requested.
        if (!(compose.activity.application as VoidHorizonApp).tab().started) {
            compose.onNodeWithTag("app_name").assertIsDisplayed()
        }
    }

    @Test
    fun debugBuildUsesConfirmedApplicationId() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        assertEquals("com.voidhorizon.browser.debug", context.packageName)
    }

    @Test
    fun appRequestsOnlyTheReviewedPermissionSet() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val info = context.packageManager.getPackageInfo(
            context.packageName,
            android.content.pm.PackageManager.GET_PERMISSIONS,
        )
        val requested = info.requestedPermissions.orEmpty().filterNot { it.endsWith(".DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION") }
        // INTERNET and the two media foreground-service permissions (BUG-016) are ours; the other
        // three are merged from GeckoView. Camera/microphone/location are runtime permissions;
        // only explicit per-page consent opens their Android prompts.
        val reviewed = setOf(
            "android.permission.INTERNET",
            // BUG-110: Android 17 runtime permission (Nearby devices), asked only after a tap on Allow.
            "android.permission.ACCESS_LOCAL_NETWORK",
            "android.permission.CAMERA",
            "android.permission.RECORD_AUDIO",
            "android.permission.ACCESS_COARSE_LOCATION",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.FOREGROUND_SERVICE",
            "android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK",
            "android.permission.ACCESS_NETWORK_STATE",
            "android.permission.WAKE_LOCK",
            "android.permission.MODIFY_AUDIO_SETTINGS",
        )
        assertEquals("unexpected permissions: $requested", reviewed, requested.toSet())
    }
}
