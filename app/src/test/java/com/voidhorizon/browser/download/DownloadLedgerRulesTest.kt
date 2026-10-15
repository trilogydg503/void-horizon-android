package com.voidhorizon.browser.download

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class DownloadLedgerRulesTest {
    private val valid = SavedDownload("4be72b10-788a-4c98-8ae4-f9178a1e39fb", "report.txt", 30, 1, "DONE", false, 5, 1, "v1")

    @Test fun rejectsHostileRecordsAndNonterminalStates() {
        assertTrue(DownloadLedgerRules.valid(valid))
        for (bad in listOf(valid.copy(id = "../id"), valid.copy(name = "../report.txt"),
            valid.copy(name = "a\u202eb.txt"), valid.copy(bytes = -1), valid.copy(time = 0),
            valid.copy(outcome = "RUNNING"), valid.copy(fileId = -1), valid.copy(fileAdded = null),
            valid.copy(outcome = "FAILED"), valid.copy(mediaVersion = ""))) {
            assertFalse(bad.toString(), DownloadLedgerRules.valid(bad))
        }
        assertTrue(DownloadLedgerRules.valid(valid.copy(fileId = null, fileAdded = null, mediaVersion = null)))
    }
}
