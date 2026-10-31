"""Slice 10b follow-up (found in review before commit): expire before taking a picker answer.

SaveAsGate.answer() drops a choice that is past its deadline without returning it. If the
picker answered after the 5-minute limit but before the timer ran (the timer is a Handler,
which does not count deep sleep), chosen() let the gate drop the choice silently: the
response was never closed and nothing was listed. chosen() now runs the expiry check first,
with the same timestamp, so an overdue choice is always closed and listed as cancelled.
"""
from patch_support import apply

CONTROLLER = "app/src/main/java/com/voidhorizon/browser/download/DownloadController.kt"

apply([
    (CONTROLLER, [
        ("""    fun chosen(document: Uri?) {
        val choice = saveAs.answer(SystemClock.elapsedRealtime())
        choosing = saveAs.current
        if (choice == null) {
            checkExpiry()
            // The choice is gone; the picker may still have created an empty document.
""", """    fun chosen(document: Uri?) {
        val now = SystemClock.elapsedRealtime()
        checkExpiry(now) // first: an overdue choice is closed and listed, never dropped silently
        val choice = saveAs.answer(now)
        choosing = saveAs.current
        if (choice == null) {
            // The choice is gone; the picker may still have created an empty document.
"""),
        ("""    private fun checkExpiry() {
        val choice = saveAs.expire(SystemClock.elapsedRealtime()) ?: return
""", """    private fun checkExpiry(now: Long = SystemClock.elapsedRealtime()) {
        val choice = saveAs.expire(now) ?: return
"""),
    ]),
])
