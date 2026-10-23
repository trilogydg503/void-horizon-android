"""GeckoView's @FetchFlags IntDef lacks flag=true although FETCH_FLAGS_* are bits (1, 2, 8, ...)."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
    ('''import android.content.Context
import android.content.pm.ApplicationInfo
''', '''import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.ApplicationInfo
'''),
    ('''     * no redirects, not cached, at most [EngineVersions.MAX_BYTES]. [done] runs on the main thread.
     */
    private fun fetchVersionList(url: String, done: (ByteArray?) -> Unit) {
''', '''     * no redirects, not cached, at most [EngineVersions.MAX_BYTES]. [done] runs on the main thread.
     * WrongConstant: GeckoView documents `flags` as a bitfield (values 1, 2, 8, ...), but its
     * @FetchFlags IntDef is not declared with flag = true.
     */
    @SuppressLint("WrongConstant")
    private fun fetchVersionList(url: String, done: (ByteArray?) -> Unit) {
'''),
])])
