"""Authorize read-only session binding and keep pending/stale document status truthful."""
from patch_support import apply

if __name__ == "__main__":
    apply([
        ("app/src/main/assets/shield/manifest.json", [
            ('"version": "0.3.0"', '"version": "0.3.1"'),
            ('    "nativeMessaging",\n', '    "nativeMessaging",\n    "nativeMessagingFromContent",\n'),
        ]),
        ("tools/shield/src/background.js", [
            ('let initialize;\n', 'let initialize;\nlet rejectConfiguration;\n'),
            ('const configuration = new Promise(resolve => { initialize = resolve; });',
             'const configuration = new Promise((resolve, reject) => { initialize = resolve; rejectConfiguration = reject; });'),
            ("        catch { report({ event: 'FAILED' }); }",
             "        catch { rejectConfiguration(new Error('Site preferences failed validation')); }"),
        ]),
        ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
            ('        status is ShieldStatus.Active -> stringResource(\n            if (engine.protection.connected && tab.protection.state?.off == true) R.string.shield_site_off_strip\n            else R.string.shield_on_strip,\n        )',
             '''        status is ShieldStatus.Active -> when {
            !engine.protection.connected || tab.protection.state?.url != tab.url -> stringResource(R.string.shield_ready_strip)
            tab.protection.state?.off == true -> stringResource(R.string.shield_site_off_strip)
            else -> stringResource(R.string.shield_on_strip)
        }'''),
        ]),
        ("app/src/main/res/values/strings.xml", [
            ('    <string name="shield_on_strip">', '    <string name="shield_ready_strip">Horizon Shield is ready · site status pending</string>\n    <string name="shield_on_strip">'),
        ]),
    ])
