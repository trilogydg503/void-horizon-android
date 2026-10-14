"""Cancel the full native-to-Android permission operation exactly once."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/permissions/CapturePermissions.kt", [(
    '    private var resolve: ((Boolean) -> Unit)? = null',
    '    private var resolve: ((Boolean) -> Unit)? = null\n'
    '    private var finishPending: ((Boolean) -> Unit)? = null',
), (
    '        val callback = resolve\n        resolve = null\n        request = null\n        callback?.invoke(false)',
    '        val callback = finishPending\n        finishPending = null\n'
    '        resolve = null\n        request = null\n        callback?.invoke(false)',
), (
    '        if (!eligible(session, uri) || resolve != null || names.isEmpty()) { complete(false); return }\n'
    '        val token = revision\n'
    '        val stillValid = { token == revision && eligible(session, uri) }\n'
    '        request = Request(origin!!, Manifest.permission.CAMERA in names, Manifest.permission.RECORD_AUDIO in names, appCapability)\n'
    '        resolve = { allow ->\n'
    '            if (!allow || !stillValid()) complete(false)\n'
    '            else runtime.request(names) { granted -> complete(granted && stillValid()) }\n'
    '        }\n'
    '        // A page cannot retain an unanswered native prompt indefinitely.\n'
    '        main.postDelayed({ if (token == revision && resolve != null) invalidate() }, 60_000)',
    '        if (!eligible(session, uri) || finishPending != null || names.isEmpty()) { complete(false); return }\n'
    '        val token = revision\n'
    '        val stillValid = { token == revision && eligible(session, uri) }\n'
    '        var settled = false\n'
    '        val finish: (Boolean) -> Unit = { allowed ->\n'
    '            if (!settled) {\n'
    '                settled = true\n'
    '                finishPending = null\n'
    '                resolve = null\n'
    '                request = null\n'
    '                complete(allowed)\n'
    '            }\n'
    '        }\n'
    '        finishPending = finish\n'
    '        request = Request(origin!!, Manifest.permission.CAMERA in names, Manifest.permission.RECORD_AUDIO in names, appCapability)\n'
    '        resolve = { allow ->\n'
    '            if (!allow || !stillValid()) finish(false)\n'
    '            else runtime.request(names) { granted -> finish(granted && stillValid()) }\n'
    '        }\n'
    '        // Bound both native and Android stages. The system dialog itself belongs to Android.\n'
    '        main.postDelayed({ if (token == revision && finishPending != null) invalidate() }, 60_000)',
)])])
