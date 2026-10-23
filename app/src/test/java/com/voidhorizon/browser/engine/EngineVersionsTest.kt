package com.voidhorizon.browser.engine

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class EngineVersionsTest {
    private fun metadata(vararg versions: String, artifact: String = "geckoview-arm64-v8a") = """<?xml version="1.0" encoding="UTF-8"?>
<metadata><groupId>org.mozilla.geckoview</groupId><artifactId>$artifact</artifactId><versioning>
<latest>${versions.last()}</latest><versions>${versions.joinToString("") { "<version>$it</version>" }}</versions></versioning></metadata>"""

    private val installed = "158.0.20261021001945"

    @Test fun newestIsNumericNotLexicographic() {
        // Mozilla's list is lexicographic: "99.x" sorts after "158.x".
        assertEquals(installed, EngineVersions.newest(metadata("100.0.20220503191920", installed, "99.0.20220411174855")))
        assertEquals("159.0.20261103000000", EngineVersions.newest(metadata(installed, "159.0.20261103000000", "99.0.20220411174855")))
    }

    @Test fun sameMajorNewerBuildIsAnUpdate() {
        val later = "158.0.20261030120000"
        assertEquals(EngineUpdateState.Available(later), EngineVersions.evaluate(installed, metadata(installed, later).toByteArray()))
        assertEquals(EngineUpdateState.UpToDate, EngineVersions.evaluate(installed, metadata("158.0.20261007201254", installed).toByteArray()))
    }

    @Test fun unexpectedDocumentsFailClosed() {
        for (body in listOf(
            metadata(installed, artifact = "geckoview-nightly"),
            "<!DOCTYPE x [<!ENTITY a 'b'>]>" + metadata(installed),
            metadata("not-a-version"),
            "<html>Login</html>",
            "",
        )) {
            assertEquals(body.take(40), EngineUpdateState.Failed, EngineVersions.evaluate(installed, body.toByteArray()))
        }
        assertEquals(EngineUpdateState.Failed, EngineVersions.evaluate(installed, null))
        assertEquals(EngineUpdateState.Failed, EngineVersions.evaluate("158.0.2", metadata(installed).toByteArray()))
        val huge = ByteArray(EngineVersions.MAX_BYTES + 1) { 'x'.code.toByte() }
        assertEquals(EngineUpdateState.Failed, EngineVersions.evaluate(installed, huge))
    }

    @Test fun versionShape() {
        assertTrue(EngineVersions.parse("158.0.20261021001945")!! > EngineVersions.parse("158.0.20261007201254")!!)
        assertNull(EngineVersions.parse("158.0.2"))
        assertNull(EngineVersions.parse("158.0.20261021001945-beta"))
        assertNull(EngineVersions.parse(" 158.0.20261021001945"))
    }
}
