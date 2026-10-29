"""BUG-080: the tab-churn memory guard compared single PSS samples that can jump ~40 MB.

In a full phone run (logs\\phone-slice2-full3) one round's after-close sample read 1,230,461 KB
while the per-process breakdown read right after it summed to about 1,190,500 KB. The guard
(48 MB growth, round 0 to round 3) compared two such single samples. Each round's after-close
value is now the lowest of three samples taken 1 s apart. A leak stays in every sample, so the
guard and its 48 MB limit are unchanged; a transient spike no longer decides the result.
"""
from patch_support import apply

apply([
    ('app/src/androidTest/java/com/voidhorizon/browser/PerformanceBaselineTest.kt', [
        (
            '    private fun memory(): Pair<Int, Long> = processes().let { it.size to it.values.sum() }\n',
            '    private fun memory(): Pair<Int, Long> = processes().let { it.size to it.values.sum() }\n'
            '\n'
            '    /** BUG-080: the lowest of three samples 1 s apart; a leak stays in all of them, a transient spike does not. */\n'
            '    private fun steadyMemory(): Pair<Int, Long> =\n'
            '        (1..3).map { sample -> memory().also { if (sample < 3) SystemClock.sleep(1_000) } }.minBy { it.second }\n',
        ),
        (
            '            settle()\n'
            '            val after = memory()\n',
            '            settle()\n'
            '            val after = steadyMemory()\n',
        ),
    ]),
    ('docs/PERFORMANCE.md', [
        (
            'close them, settle 5 s, sample. Round 0 is warm-up;',
            'close them, settle 5 s, then take the lowest of three samples 1 s apart (BUG-080). Round 0 is warm-up;',
        ),
    ]),
])
