"""BUG-091: owner recovery copies move from cache to no_backup; a bookmark copy left by an
interrupted run is never applied over changed current files without an explicit choice,
and the version not kept is set aside, never deleted."""
from patch_support import apply

GUARD_OLD = '''/** Test-only two-file recovery, including key absence; never trusts a partial/corrupt copy. */
class BookmarkFilesGuard(private val dir: File, private val backup: File) {
    private val names = listOf(BookmarkStore.FILE, BookmarkStore.BACKUP_V1)
    private var original: List<ByteArray?>? = null
    private fun hash(bytes: ByteArray) = MessageDigest.getInstance("SHA-256").digest(bytes)
'''
GUARD_NEW = '''/** BUG-091: an interrupted run's copy differs from the current files; the owner decides. */
class BookmarkLeftoverException : IllegalStateException(
    "A bookmark copy from an interrupted run differs from the current bookmark files")

/** Test-only two-file recovery, including key absence; never trusts a partial/corrupt copy. */
class BookmarkFilesGuard(private val dir: File, private val backup: File) {
    private val names = listOf(BookmarkStore.FILE, BookmarkStore.BACKUP_V1)
    private var original: List<ByteArray?>? = null
    private fun hash(bytes: ByteArray) = MessageDigest.getInstance("SHA-256").digest(bytes)
    private fun current(): List<ByteArray?> = names.map { File(dir, it).takeIf(File::exists)?.let { f ->
        check(f.length() <= 32L * 1024 * 1024)
        f.readBytes()
    } }
    private fun same(a: List<ByteArray?>, b: List<ByteArray?>) =
        a.zip(b).all { (x, y) -> if (x == null) y == null else y != null && x.contentEquals(y) }

    /** Keeps [data] as plain files beside the copy; nothing the guard replaces is deleted. */
    private fun setAside(data: List<ByteArray?>): File {
        val folder = File(backup.parentFile, "vh-bookmarks-set-aside-${System.currentTimeMillis()}")
        check(!folder.exists() && folder.mkdirs())
        names.zip(data).forEach { (name, bytes) ->
            if (bytes != null) {
                val target = File(folder, name)
                FileOutputStream(target).use { it.write(bytes); it.fd.sync() }
                check(target.readBytes().contentEquals(bytes))
            }
        }
        Log.w("VHBookmarkGuard", "set aside: ${folder.name}")
        return folder
    }
'''

SNAPSHOT_OLD = '''    fun snapshot() {
        if (!backup.exists()) {
            val data = names.map { File(dir, it).takeIf(File::exists)?.let { f ->
                check(f.length() <= 32L * 1024 * 1024)
                f.readBytes()
            } }
            backup.parentFile!!.mkdirs()
            val stage = File(backup.path + ".tmp")
            FileOutputStream(stage).use { file ->
                val out = DataOutputStream(file)
                out.writeUTF("VHBookmarks1")
                data.forEach { bytes ->
                    out.writeInt(bytes?.size ?: -1)
                    if (bytes != null) { out.write(hash(bytes)); out.write(bytes) }
                }
                out.flush(); file.fd.sync()
            }
            Files.move(stage.toPath(), backup.toPath(), StandardCopyOption.ATOMIC_MOVE)
        }
        original = read() // validate every byte before setting any owner file aside
        names.forEach { check(!File(dir, it).exists() || File(dir, it).delete()) }
    }
'''
SNAPSHOT_NEW = '''    private fun write(data: List<ByteArray?>) {
        backup.parentFile!!.mkdirs()
        val stage = File(backup.path + ".tmp")
        FileOutputStream(stage).use { file ->
            val out = DataOutputStream(file)
            out.writeUTF("VHBookmarks1")
            data.forEach { bytes ->
                out.writeInt(bytes?.size ?: -1)
                if (bytes != null) { out.write(hash(bytes)); out.write(bytes) }
            }
            out.flush(); file.fd.sync()
        }
        Files.move(stage.toPath(), backup.toPath(), StandardCopyOption.ATOMIC_MOVE)
    }

    /**
     * A copy left by an interrupted run is reused when the current files are absent or equal
     * to it. If they differ, [leftover] decides (BUG-091): "restore" uses the copy and sets the
     * current files aside; "keep-current" sets the copy aside and uses the current files.
     * Anything else refuses and changes nothing.
     */
    fun snapshot(leftover: String? = null) {
        if (!backup.exists()) write(current())
        var saved = read() // validate every byte before setting any owner file aside
        val now = current()
        if (now.any { it != null } && !same(saved, now)) {
            when (leftover) {
                "restore" -> setAside(now)
                "keep-current" -> { setAside(saved); write(now); saved = read() }
                else -> throw BookmarkLeftoverException()
            }
        }
        original = saved
        names.forEach { check(!File(dir, it).exists() || File(dir, it).delete()) }
    }
'''

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/OwnerBookmarkGuard.kt", [
        ('''import androidx.test.platform.app.InstrumentationRegistry
''', '''import android.util.Log
import androidx.test.platform.app.InstrumentationRegistry
'''),
        (GUARD_OLD, GUARD_NEW),
        (SNAPSHOT_OLD, SNAPSHOT_NEW),
        ('''    private val guard by lazy { BookmarkFilesGuard(File(context.filesDir, "profile"), File(context.cacheDir, "vh-owner-bookmarks.bin")) }
    fun snapshot() = guard.snapshot()
''', '''    private val guard by lazy { BookmarkFilesGuard(File(context.filesDir, "profile"), OwnerCopies.file(context, OwnerCopies.BOOKMARKS)) }
    fun snapshot(leftover: String? = null) = guard.snapshot(leftover)
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/ProfileSafeRunner.kt", [
        ('''            // The Application keeps engine/profile stores lazy; this accesses only fixed files.
            OwnerBookmarkGuard.snapshot()
        } catch (_: Exception) {
            finish(Activity.RESULT_CANCELED, Bundle().apply {
                putString("stream", "REFUSED: bookmark isolation failed; recovery files retained. No tests started.\\n")
            })
''', '''            // The Application keeps engine/profile stores lazy; this accesses only fixed files.
            OwnerCopies.migrateLegacy(targetContext)
            val leftover = InstrumentationRegistry.getArguments().getString("vhBookmarkGuardLeftover")
                ?.takeIf { it == "restore" || it == "keep-current" }
            OwnerBookmarkGuard.snapshot(leftover)
        } catch (e: Exception) {
            val detail = if (e !is BookmarkLeftoverException) "" else "an interrupted run left a bookmark copy " +
                "that differs from the current bookmark files; choose with tools/release/resolve_bookmark_guard.py; "
            finish(Activity.RESULT_CANCELED, Bundle().apply {
                putString("stream", "REFUSED: bookmark isolation failed; ${detail}recovery files retained. No tests started.\\n")
            })
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/OwnerSessionGuard.kt", [
        (" * leaves the tests' tabs (or none); its copy stays in `cache/vh-owner-session.json` and",
         " * leaves the tests' tabs (or none); its copy stays in `no_backup/vh-owner-session.json` and"),
        ('''    private val backup get() = File(context.cacheDir, "vh-owner-session.json")''',
         '''    private val backup get() = OwnerCopies.file(context, OwnerCopies.SESSION)'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/OwnerDownloadGuard.kt", [
        ('''File(context.cacheDir, "vh-owner-downloads.bin")''', '''OwnerCopies.file(context, OwnerCopies.DOWNLOADS)'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/OwnerFilterChoiceGuard.kt", [
        ('''    private val backup get() = File(context.cacheDir, "vh-owner-filter-choice.json")''',
         '''    private val backup get() = OwnerCopies.file(context, OwnerCopies.FILTER_CHOICE)'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/BookmarkGuardLifecycleTest.kt", [
        ('''        assertTrue(File(context.cacheDir, "vh-owner-bookmarks.bin").isFile)''',
         '''        assertTrue(OwnerCopies.file(context, OwnerCopies.BOOKMARKS).isFile)'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/BookmarkReviewTest.kt", [
        ('''            next.snapshot() // recover original copy, never the test's current data''',
         '''            next.snapshot("restore") // BUG-091: only on an explicit choice; current bytes are set aside'''),
    ]),
    ("tools/release/check_bookmark_guard_refusal.py", [
        ("""'test', '-e', 'cache/vh-owner-bookmarks.bin'], capture_output=True).returncode == 0""",
         """'test', '-e', 'no_backup/vh-owner-bookmarks.bin'], capture_output=True).returncode == 0"""),
    ]),
])
