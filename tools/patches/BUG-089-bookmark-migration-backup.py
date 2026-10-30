"""Keep migration recovery copies staged/synced and refuse an invalid existing copy."""
from patch_support import apply
apply([('app/src/main/java/com/voidhorizon/browser/profile/Bookmarks.kt', [(
    '''            if (version >= 2 && diskVersion == 1 && file.exists() && !backup.exists()) {
                Files.copy(file.toPath(), backup.toPath())
            }''',
    '''            if (version >= 2 && diskVersion == 1 && file.exists()) {
                if (backup.exists()) {
                    val valid = runCatching {
                        if (backup.length() > 32L * 1024 * 1024) false else {
                            val kept = JSONObject(backup.readText(Charsets.UTF_8))
                            kept.getInt("version") == 1 && kept.optJSONArray("bookmarks") != null
                        }
                    }.getOrDefault(false)
                    if (!valid) throw IOException("Invalid migration recovery copy; retained")
                } else {
                    val stagedBackup = File(dir, "$BACKUP_V1.tmp")
                    try {
                        val bytes = file.readBytes()
                        stagedBackup.outputStream().use { output -> output.write(bytes); output.fd.sync() }
                        if (!stagedBackup.readBytes().contentEquals(bytes)) throw IOException("Recovery copy mismatch")
                        Files.move(stagedBackup.toPath(), backup.toPath(), StandardCopyOption.ATOMIC_MOVE)
                    } finally { stagedBackup.delete() }
                }
            }''',
)])])
