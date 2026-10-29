"""BUG-080 (second step): widen the tab-churn sample window from ~2 s to ~7.5 s.

Full run logs\\phone-slice2-full4 with the lowest-of-three sample: rounds 0-2 after close were
1,138,789 / 1,138,961 / 1,142,274 KB, and round 3 read 1,218,189 KB in all three samples. The
per-process breakdown taken right after summed to about 1,144,900 KB. The main process had grown
8 MB since round 0, and the only change was a content process being replaced (a new
sandboxed_tab pid). A freshly started engine process reads high for a few seconds, longer than
the 2 s window. The lowest of six samples 1.5 s apart covers that start-up. The 48 MB guard is
unchanged, and a real leak still shows in every sample.
"""
from patch_support import apply

apply([
    ('app/src/androidTest/java/com/voidhorizon/browser/PerformanceBaselineTest.kt', [
        (
            '    /** BUG-080: the lowest of three samples 1 s apart; a leak stays in all of them, a transient spike does not. */\n'
            '    private fun steadyMemory(): Pair<Int, Long> =\n'
            '        (1..3).map { sample -> memory().also { if (sample < 3) SystemClock.sleep(1_000) } }.minBy { it.second }\n',
            '    /**\n'
            '     * BUG-080: the lowest of six samples 1.5 s apart. A leak stays in all of them; a transient spike\n'
            '     * (a replacement content process still starting up reads high for a few seconds) does not.\n'
            '     */\n'
            '    private fun steadyMemory(): Pair<Int, Long> =\n'
            '        (1..6).map { sample -> memory().also { if (sample < 6) SystemClock.sleep(1_500) } }.minBy { it.second }\n',
        ),
    ]),
    ('docs/PERFORMANCE.md', [
        (
            'then take the lowest of three samples 1 s apart (BUG-080).',
            'then take the lowest of six samples 1.5 s apart (BUG-080: a replacement content process reads high while it starts).',
        ),
    ]),
])
