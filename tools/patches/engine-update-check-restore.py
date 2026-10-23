"""Engine update test hook: null restores the real fetcher (real-network test after fake ones)."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
    ('''    /** Debug instrumentation only: substitute the network answer. */
    fun engineUpdateFetcherForTesting(fetcher: (String, (ByteArray?) -> Unit) -> Unit) {
''', '''    /** Debug instrumentation only: substitute the network answer; null restores the real fetch. */
    fun engineUpdateFetcherForTesting(fetcher: ((String, (ByteArray?) -> Unit) -> Unit)?) {
'''),
])])
