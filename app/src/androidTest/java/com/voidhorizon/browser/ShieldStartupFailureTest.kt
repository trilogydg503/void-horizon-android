package com.voidhorizon.browser

import android.os.SystemClock
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.SearchSettings
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlayback
import java.io.File
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

/** Fault variant requires vhControlFault=true and a fresh process; otherwise checks normal startup. */
@RunWith(AndroidJUnit4::class)
class ShieldStartupFailureTest {
    @Test
    fun bug013StartupGateWithOptionalIsolatedControlFailure() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val context = instrumentation.targetContext
        val app = context.applicationContext as VoidHorizonApp
        if (InstrumentationRegistry.getArguments().getString("vhControlFault") != "true") {
            lateinit var normal: BrowserEngine
            instrumentation.runOnMainSync { normal = app.engine() }
            until(25_000) { normal.shield is ShieldStatus.Active }
            instrumentation.runOnMainSync { assertTrue(normal.navigationAllowed) }
            return
        }
        val existing = VoidHorizonApp::class.java.getDeclaredField("engine").apply { isAccessible = true }.get(app)
        check(existing == null) { "Run the fault variant alone before a runtime exists" }
        val stage = File(context.cacheDir, "vh-control-fault-stage.txt")
        val proceed = File(context.cacheDir, "vh-control-fault-proceed")
        stage.delete()
        proceed.delete()
        lateinit var engine: BrowserEngine
        lateinit var tab: BrowserTab
        var created = false
        try {
            instrumentation.runOnMainSync {
                engine = BrowserEngine.create(context, connectControlsForTesting = false)
                tab = BrowserTab(engine, SearchSettings(context), MediaPlayback(context))
                created = true
                tab.submit("http://localhost:8713/panel.html?run=startupfault")
            }
            until(25_000) { engine.shield is ShieldStatus.Failed }
            instrumentation.runOnMainSync {
                assertFalse(engine.navigationAllowed)
                assertNotNull(tab.pendingUrl)
                assertFalse(tab.loading)
            }
            // The PC audits zero server arrivals here, then creates this project-owned cache marker.
            stage.writeText("FAILED_WAITING_CHOICE", Charsets.UTF_8)
            until(30_000) { proceed.isFile }
            instrumentation.runOnMainSync { engine.chooseContinueWithoutShield() }
            until(15_000) { tab.pendingUrl == null && !tab.loading && tab.url.contains("run=startupfault") && tab.title.isNotEmpty() }
            instrumentation.runOnMainSync {
                assertTrue(engine.continueWithoutShield)
                assertTrue(engine.navigationAllowed)
            }
            stage.writeText("PASS_EXPLICIT_CHOICE_LOADED", Charsets.UTF_8)
        } finally {
            proceed.delete()
            if (created) instrumentation.runOnMainSync { engine.protection.unbind(tab.session); tab.session.close() }
        }
    }

    private fun until(timeout: Long, condition: () -> Boolean) {
        val start = SystemClock.elapsedRealtime()
        while (true) {
            var satisfied = false
            InstrumentationRegistry.getInstrumentation().runOnMainSync { satisfied = condition() }
            if (satisfied) return
            if (SystemClock.elapsedRealtime() - start > timeout) throw AssertionError("Fault scenario exceeded $timeout ms")
            SystemClock.sleep(50)
        }
    }
}
