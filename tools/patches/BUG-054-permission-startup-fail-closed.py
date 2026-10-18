"""BUG-054: failed startup permission enumeration must never release navigation."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/permissions/StoredSitePermissions.kt", [
        ("import org.mozilla.geckoview.StorageController\n", "import org.mozilla.geckoview.StorageController\nimport org.mozilla.geckoview.GeckoResult\n"),
        ('''    /** Removes every stored app-answered record; [done] runs once, at the latest after a bounded wait. */
    fun clearAll(done: () -> Unit) {
        var finished = false
        val finish = { if (!finished) { finished = true; done() } }
        main.postDelayed({ if (!finished) Log.w(TAG, "Stored permission check timed out"); finish() }, CLEAR_TIMEOUT_MS)
        storage.allPermissions.accept({ list ->
            forget(list.orEmpty())
            finish()
        }, { error ->
            Log.w(TAG, "Stored permission check failed: ${error?.javaClass?.simpleName ?: "unknown"}")
            finish()
        })
    }
''', '''    /** A bounded attempt. Only a successful enumeration/removal reports true; late results are ignored. */
    fun clearAll(
        readPermissions: () -> GeckoResult<List<ContentPermission>> = { storage.allPermissions },
        timeoutMs: Long = CLEAR_TIMEOUT_MS,
        done: (Boolean) -> Unit,
    ) {
        var finished = false
        val finish = { success: Boolean -> if (!finished) { finished = true; done(success) } }
        main.postDelayed({
            if (!finished) {
                Log.w(TAG, "Stored permission check timed out")
                finish(false)
            }
        }, timeoutMs)
        try {
            readPermissions().accept({ list ->
                if (!finished) {
                    val success = runCatching { requireNotNull(list); forget(list) }.isSuccess
                    if (!success) Log.w(TAG, "Stored permission removal failed")
                    finish(success)
                }
            }, { error ->
                if (!finished) {
                    Log.w(TAG, "Stored permission check failed: ${error?.javaClass?.simpleName ?: "unknown"}")
                    finish(false)
                }
            })
        } catch (_: Exception) {
            Log.w(TAG, "Stored permission query failed")
            finish(false)
        }
    }
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ('''    var storedPermissionsCleared: Boolean by mutableStateOf(false)
        private set
''', '''    var storedPermissionsCleared: Boolean by mutableStateOf(false)
        private set

    /** BUG-054: a failed check keeps navigation blocked and offers an explicit retry. */
    var storedPermissionsFailed: Boolean by mutableStateOf(false)
        private set
'''),
        ('''    private fun clearStoredPermissions() {
        storedPermissions.clearAll {
            storedPermissionsCleared = true
            if (navigationAllowed) notifyReady()
        }
    }
''', '''    fun retryStoredPermissions() {
        if (storedPermissionsFailed) clearStoredPermissions()
    }

    private fun clearStoredPermissions(
        readPermissions: () -> GeckoResult<List<org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission>> =
            { runtime.storageController.allPermissions },
        timeoutMs: Long = 5_000L,
    ) {
        storedPermissionsCleared = false
        storedPermissionsFailed = false
        storedPermissions.clearAll(readPermissions, timeoutMs) { success ->
            storedPermissionsCleared = success
            storedPermissionsFailed = !success
            if (navigationAllowed) notifyReady()
        }
    }

    /** Instrumentation fault injection; production callers cannot supply a fake permission result. */
    fun checkStoredPermissionsForTesting(
        readPermissions: () -> GeckoResult<List<org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission>>,
        timeoutMs: Long = 5_000L,
    ) {
        require(debuggable) { "Permission fault injection is debug-only" }
        clearStoredPermissions(readPermissions, timeoutMs)
    }
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('text = stringResource(R.string.waiting_for_shield),',
         'text = stringResource(if (!engine.storedPermissionsCleared) R.string.waiting_for_permissions else R.string.waiting_for_shield),'),
        ('''        TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },
            modifier = Modifier.testTag("shield_panel_open")) { Text(stringResource(R.string.shield_details)) }
''', '''        if (!engine.storedPermissionsCleared) {
            Text(
                stringResource(if (engine.storedPermissionsFailed) R.string.permissions_startup_failed else R.string.permissions_startup_checking),
                color = if (engine.storedPermissionsFailed) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier.testTag("permissions_startup_status"),
            )
            if (engine.storedPermissionsFailed) {
                TextButton(onClick = engine::retryStoredPermissions, modifier = Modifier.testTag("permissions_startup_retry")) {
                    Text(stringResource(R.string.permissions_startup_retry))
                }
            }
        }
        TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },
            modifier = Modifier.testTag("shield_panel_open")) { Text(stringResource(R.string.shield_details)) }
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('    <string name="waiting_for_shield">Waiting for Horizon Shield before loading the page…</string>\n',
         '    <string name="waiting_for_permissions">Waiting for the site permission check before loading the page…</string>\n'
         '    <string name="waiting_for_shield">Waiting for Horizon Shield before loading the page…</string>\n'),
        ('    <string name="licences_open">Licences &amp; notices</string>\n',
         '    <string name="permissions_startup_checking">Checking saved site permissions before browsing…</string>\n'
         '    <string name="permissions_startup_failed">Saved site permissions could not be reset. Browsing is paused to keep page consent private.</string>\n'
         '    <string name="permissions_startup_retry">Retry permission check</string>\n'
         '    <string name="licences_open">Licences &amp; notices</string>\n'),
    ]),
])
