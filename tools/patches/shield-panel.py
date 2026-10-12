r"""Wire Shield panel, per-document counts and persisted normal-site controls.
Run python tools\patches\shield-panel.py, then npm run build in tools/shield.
All-target exact-anchor preflight and idempotency provided by patch_support.
"""
from patch_support import apply

PKG = "app/src/main/java/com/voidhorizon/browser/"
CONTROL = '''
const policy = new SitePolicy();
let nativePort = null;
let initialize;
let rejectConfiguration;
let initialized = false;
const configuration = new Promise((resolve, reject) => { initialize = resolve; rejectConfiguration = reject; });
let connectionAttempts = 0;

function connectControls() {
  if (++connectionAttempts > 60) return; // Bounded startup/reconnect; never permanent polling.
  try {
    const port = browser.runtime.connectNative(NATIVE_APP);
    nativePort = port;
    port.onMessage.addListener(command => {
      if (command?.command === 'INIT' && !initialized) {
        try { policy.initialize(command.offSites); initialized = true; initialize(); }
        catch { rejectConfiguration(new Error('Site preferences failed validation')); }
      } else if (command?.command === 'SNAPSHOT' && Number.isInteger(command.tabId)) {
        publish(policy.pages.get(command.tabId));
      } else if (command?.command === 'MODE' && initialized && Number.isInteger(command.request)) {
        const ok = policy.setMode(command);
        if (ok) {
          for (const page of policy.pages.values()) publish(page);
        }
        report({ event: 'MODE_RESULT', request: command.request, ok, offSites: [...policy.off].sort() });
      }
    });
    port.onDisconnect.addListener(() => {
      if (nativePort === port) nativePort = null;
      setTimeout(connectControls, 250);
    });
  } catch { setTimeout(connectControls, 250); }
}
connectControls();

function publish(page) {
  if (page) report({ event: 'STATE', page: policy.snapshot(page) });
}
browser.tabs.onRemoved.addListener(id => policy.pages.delete(id));
browser.tabs.onUpdated.addListener((id, changes) => {
  if (changes.url) publish(policy.sameDocumentUrl(id, changes.url));
});
'''
PATCHES = [
    ("tools/shield/src/background.js", [
        ('import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";\n',
         'import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";\nimport { SitePolicy } from "./site-policy.js";\n'),
        ('const NATIVE_APP = "horizon";\n', 'const NATIVE_APP = "horizon";\n' + CONTROL),
        ('    browser.runtime.sendNativeMessage(NATIVE_APP, msg).catch(() => {});',
         '    if (nativePort) nativePort.postMessage(msg);\n    else browser.runtime.sendNativeMessage(NATIVE_APP, msg).catch(() => {});'),
        ('const ready = Promise.all([loadAsset("engine.bin", "bytes"), loadAsset("engine-info.json", "json")]).then(',
         'const ready = Promise.all([loadAsset("engine.bin", "bytes"), loadAsset("engine-info.json", "json"), configuration]).then('),
        ('  async (details) => {\n    let blocker;',
         '  async (details) => {\n    const page = policy.observe(details);\n    if (details.type === "main_frame") publish(page);\n    let blocker;'),
        ('    const response = blocker.onBeforeRequest(browser, details) || {};\n    if (response.cancel || response.redirectUrl) {\n      report({',
         '    if (policy.disabled(page)) return {};\n    const response = blocker.onBeforeRequest(browser, details) || {};\n    if (response.cancel || response.redirectUrl) {\n      policy.count(page, details.requestId);\n      publish(page);\n      if (!details.incognito) report({'),
        ('browser.runtime.onMessage.addListener((msg, sender) =>\n  ready.then(({ blocker }) => blocker.onRuntimeMessage(browser, msg, sender))\n);',
         '''browser.runtime.onMessage.addListener(async (msg, sender) => {
  const { blocker } = await ready;
  const page = policy.pages.get(sender.tab?.id);
  if (msg?.action === "horizon-bind" && sender.frameId === 0 && page) {
    // The content script cannot supply the tab, site or counters; use browser-owned sender data.
    if (sender.url !== page.url) return null;
    return policy.snapshot(page);
  }
  if (msg?.action !== "getCosmeticsFilters") return undefined;
  if (policy.disabled(page)) return { active: false, styles: '', scripts: [], extended: [] };
  return blocker.onRuntimeMessage(browser, msg, sender);
});'''),
        ('      ruleCount: info.networkFilters + info.cosmeticFilters,',
         '      ruleCount: info.networkFilters + info.cosmeticFilters,\n      lists: info.lists,'),
    ]),
    ("tools/shield/src/content.js", [
        ('injectCosmetics(window, true);', '''injectCosmetics(window, true);

// Session binding is read-only and confined to the extension sandbox, never exposed to page JS.
if (window === window.top) {
  browser.runtime.sendMessage({ action: "horizon-bind" }).then(page => {
    if (page) return browser.runtime.sendNativeMessage("horizon", { event: "BIND", page });
  }).catch(() => {});
}'''),
    ]),
    ("tools/shield/package.json", [
        ('"test": "node test.mjs"', '"test": "node test.mjs && node --test policy.test.mjs"'),
        ('"@ghostery/adblocker-webextension-cosmetics": "2.20.1"',
         '"@ghostery/adblocker-webextension-cosmetics": "2.20.1",\n    "tldts-experimental": "7.4.18"'),
    ]),
    ("tools/shield/package-lock.json", [
        ('"@ghostery/adblocker-webextension-cosmetics": "2.20.1"',
         '"@ghostery/adblocker-webextension-cosmetics": "2.20.1",\n        "tldts-experimental": "7.4.18"'),
    ]),
    ("app/src/main/assets/shield/manifest.json", [
        ('"version": "0.2.0"', '"version": "0.3.3"'),
        ('    "nativeMessaging",\n', '    "nativeMessaging",\n    "nativeMessagingFromContent",\n'),
    ]),
    (PKG + "engine/BrowserEngine.kt", [
        ('import org.json.JSONObject\n',
         'import org.json.JSONObject\nimport com.voidhorizon.browser.shield.ShieldController\n'),
        ('data class Active(val ruleset: String, val ruleCount: Int)',
         'data class Active(val ruleset: String, val ruleCount: Int, val lists: List<String> = emptyList())'),
        ('    private val debuggable: Boolean,\n) {',
         '    private val debuggable: Boolean,\n    context: Context,\n) {\n    val protection = ShieldController(context)\n'),
        ('            ext.setMessageDelegate(ShieldMessages(), NATIVE_APP)',
         '            protection.attach(ext)\n            ext.setMessageDelegate(ShieldMessages(), NATIVE_APP)'),
        ('    private inner class ShieldMessages : WebExtension.MessageDelegate {\n',
         '    private inner class ShieldMessages : WebExtension.MessageDelegate {\n        override fun onConnect(port: WebExtension.Port) {\n            protection.connect(port, ::receive)\n        }\n\n'),
        ('            val json = message as? JSONObject ?: return null\n            when (json.optString("event")) {',
         '            if (nativeApp != NATIVE_APP || sender.webExtension.id != SHIELD_ID ||\n                sender.environmentType != WebExtension.MessageSender.ENV_TYPE_EXTENSION || sender.session != null) return null\n            val json = message as? JSONObject ?: return null\n            receive(json)\n            return null\n        }\n\n        private fun receive(json: JSONObject) {\n            when (json.optString("event")) {'),
        ('shield = ShieldStatus.Active(json.optString("ruleset", "unknown"), json.optInt("ruleCount", 0))',
         '''val lists = json.optJSONArray("lists")
                    val labels = if (lists == null) emptyList() else (0 until lists.length()).map {
                        val list = lists.getJSONObject(it)
                        "${list.optString("title")} · ${list.optString("version")}"
                    }
                    shield = ShieldStatus.Active(json.optString("ruleset", "unknown"), json.optInt("ruleCount", 0), labels)'''),
        ('"BLOCK" -> if (debuggable)', '"BLOCK" -> if (debuggable && !json.optBoolean("incognito"))'),
        ('            return null\n        }\n    }\n\n    companion object {',
         '            // Background messages never invoke page or native code.\n        }\n    }\n\n    companion object {'),
        ('return BrowserEngine(runtime, debuggable).also', 'return BrowserEngine(runtime, debuggable, app).also'),
    ]),
    (PKG + "browser/BrowserTab.kt", [
        ('    private var lastRequestedUrl: String? = null',
         '    var protection by mutableStateOf(engine.protection.bind(session))\n        private set\n\n    private var lastRequestedUrl: String? = null'),
        ('        session = newSession().also { it.open(engine.runtime) }',
         '        engine.protection.unbind(session)\n        session = newSession().also { protection = engine.protection.bind(it); it.open(engine.runtime) }'),
    ]),
    (PKG + "ui/BrowserScreen.kt", [
        ('            ShieldStrip(engine)', '            ShieldStrip(engine, tab)'),
        ('private fun ShieldStrip(engine: BrowserEngine) {\n    val status = engine.shield',
         'private fun ShieldStrip(engine: BrowserEngine, tab: BrowserTab) {\n    var panel by remember { mutableStateOf(false) }\n    val focus = LocalFocusManager.current\n    val keyboard = LocalSoftwareKeyboardController.current\n    if (panel) ShieldPanel(engine, tab) { panel = false }\n    val status = engine.shield'),
        ('        status is ShieldStatus.Active ->\n            stringResource(R.string.shield_active_rules, status.ruleset, "%,d".format(status.ruleCount))',
         '''        status is ShieldStatus.Active -> when {
            !engine.protection.connected || tab.protection.state?.url != tab.url -> stringResource(R.string.shield_ready_strip)
            tab.protection.state?.off == true -> stringResource(R.string.shield_site_off_strip)
            else -> stringResource(R.string.shield_on_strip)
        }'''),
        ('        if (status is ShieldStatus.Failed) {\n            Row(horizontalArrangement',
         '        TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },\n            modifier = Modifier.testTag("shield_panel_open")) { Text(stringResource(R.string.shield_details)) }\n        if (status is ShieldStatus.Failed) {\n            Row(horizontalArrangement'),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('    <string name="shield_starting">', '''    <string name="shield_details">Shield details</string>
    <string name="shield_ready_strip">Horizon Shield is ready · site status pending</string>
    <string name="shield_on_strip">Horizon Shield is on</string>
    <string name="shield_site_off_strip">Horizon Shield is off for this site</string>
    <string name="shield_panel_title">Horizon Shield</string>
    <string name="shield_no_page">Open a web page to view its site protection.</string>
    <string name="shield_site">Site: %1$s</string>
    <string name="shield_page_count">Requests prevented this document: %1$s</string>
    <string name="shield_count_note">Counts reset on a new document request or reload. Retries with the same request ID count once; cosmetic hiding and Gecko blocks are excluded. At 4,096 the count is capped.</string>
    <string name="shield_mode_balanced">Balanced · EasyList + EasyPrivacy</string>
    <string name="shield_mode_off">Off for this site</string>
    <string name="shield_turn_off">Turn off for this site</string>
    <string name="shield_turn_on">Turn on for this site</string>
    <string name="shield_choice_note">Applies to this site and its subdomains in normal browsing. Private sessions stay protected. No automatic reload: use Reload when ready to apply this to already loaded content.</string>
    <string name="shield_reload">Reload this page</string>
    <string name="shield_lists">Bundled lists · no in-app updates yet</string>
    <string name="shield_gecko">Gecko engine data (separate): Mozilla tracker lists and URL decoration rules; certificate revocation data. Safe Browsing is off. This site choice changes Horizon Shield only.</string>
    <string name="shield_controls_unavailable">Site controls are unavailable while Shield connects.</string>
    <string name="shield_starting">'''),
    ]),
]

if __name__ == "__main__":
    apply(PATCHES)
