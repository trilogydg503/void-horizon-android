"""BUG-073: re-enable the built-in Shield when the engine left it USER/APP-disabled (GeckoView 159).

After ensureBuiltIn, ShieldRecovery decides whether to clear engine-set USER/APP flags; any
other disabled state fails visibly at once instead of a silent 20 s startup timeout.
"""
from patch_support import apply
apply([('app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt', [
    (
        'import com.voidhorizon.browser.shield.ShieldController\n',
        'import com.voidhorizon.browser.shield.ShieldController\nimport com.voidhorizon.browser.shield.ShieldRecovery\n',
    ),
    (
        '        runtime.webExtensionController.ensureBuiltIn(SHIELD_URI, SHIELD_ID).accept({ ext ->\n'
        '            if (ext == null) {\n'
        '                fail("Shield extension did not install")\n'
        '                return@accept\n'
        '            }\n'
        '            protection.attach(ext)\n',
        '        runtime.webExtensionController.ensureBuiltIn(SHIELD_URI, SHIELD_ID).then { ext -> enabled(ext) }.accept({ ext ->\n'
        '            if (ext == null) {\n'
        '                fail("Shield extension did not install")\n'
        '                return@accept\n'
        '            }\n'
        '            if (!ext.metaData.enabled) {\n'
        '                fail("Shield extension is disabled by the engine (flags ${ext.metaData.disabledFlags})")\n'
        '                return@accept\n'
        '            }\n'
        '            protection.attach(ext)\n',
    ),
    (
        '    private fun fail(reason: String) {\n',
        '    /** BUG-073: clears engine-set USER/APP disabled flags on the built-in Shield (ShieldRecovery). */\n'
        '    private fun enabled(ext: WebExtension?): GeckoResult<WebExtension> {\n'
        '        if (ext == null) return GeckoResult.fromValue(null)\n'
        '        val sources = ShieldRecovery.enableSources(ext.metaData.enabled, ext.metaData.disabledFlags)\n'
        '        if (sources.isNullOrEmpty()) return GeckoResult.fromValue(ext)\n'
        '        Log.w(TAG, "Shield was disabled by the engine (flags ${ext.metaData.disabledFlags}); re-enabling the built-in")\n'
        '        return sources.fold(GeckoResult.fromValue(ext)) { result, source ->\n'
        '            result.then { current -> runtime.webExtensionController.enable(current!!, source) }\n'
        '        }\n'
        '    }\n'
        '\n'
        '    private fun fail(reason: String) {\n',
    ),
])])
