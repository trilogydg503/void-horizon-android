"""Slice 8: the app side of the request inspector (Shield panel entry, sheet state, port
routing, strings) and its phone-suite audit."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt", [
        ('''    var connected: Boolean by mutableStateOf(false)
        private set
''', '''    var connected: Boolean by mutableStateOf(false)
        private set

    /** Slice 8: opt-in, in-memory decisions for one tab; cleared whenever the port changes. */
    val inspector = RequestInspector { send(it) }
'''),
        ('''        port?.disconnect()
        port = candidate
        connected = true
''', '''        port?.disconnect()
        port = candidate
        connected = true
        inspector.reset()
'''),
        ('''                    "STATE" -> decode(json.optJSONObject("page"))?.let { update(it) }
''', '''                    "STATE" -> decode(json.optJSONObject("page"))?.let { update(it) }
                    "REQUEST" -> inspector.onEvent(json)
'''),
        ('''                port = null
                connected = false
                changing = false
''', '''                port = null
                connected = false
                inspector.reset()
                changing = false
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/ShieldPanel.kt", [
        ('''fun ShieldPanel(engine: BrowserEngine, tab: BrowserTab, dismiss: () -> Unit) {''',
         '''fun ShieldPanel(engine: BrowserEngine, tab: BrowserTab, inspect: () -> Unit = {}, dismiss: () -> Unit) {'''),
        ('''                TextButton(onClick = { dismiss(); tab.reload() }, modifier = Modifier.testTag("shield_reload")) {
                    Text(stringResource(R.string.shield_reload))
                }
''', '''                TextButton(onClick = { dismiss(); tab.reload() }, modifier = Modifier.testTag("shield_reload")) {
                    Text(stringResource(R.string.shield_reload))
                }
                TextButton(onClick = inspect, modifier = Modifier.testTag("inspector_open")) {
                    Text(stringResource(R.string.inspector_open))
                }
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''    var panel by remember { mutableStateOf(false) }
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    if (panel) ShieldPanel(engine, tab) { panel = false }
''', '''    var panel by remember { mutableStateOf(false) }
    var inspecting by remember { mutableStateOf(false) }
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    if (panel) ShieldPanel(engine, tab, inspect = { panel = false; inspecting = true }) { panel = false }
    if (inspecting) RequestInspectorSheet(engine, tab) { inspecting = false }
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''</resources>''', '''    <string name="inspector_open">Open request inspector</string>
    <string name="inspector_title">Request inspector</string>
    <string name="inspector_note">Horizon Shield’s decisions for requests this tab makes while the inspector is open, newest first, up to 200. Allowed means Shield let a request through, not that the server answered. Addresses show only the site; paths, queries and sign-in details are never shown. Cosmetic hiding and requests not tied to this tab are not listed. Nothing is saved: closing the inspector, switching tabs or closing the tab clears it.</string>
    <string name="inspector_pause">Pause</string>
    <string name="inspector_resume">Resume</string>
    <string name="inspector_clear">Clear</string>
    <string name="inspector_reload">Reload page</string>
    <string name="inspector_close">Close inspector</string>
    <string name="inspector_counts">Shown: %1$d · Older, discarded: %2$d</string>
    <string name="inspector_paused">Paused: new requests are not recorded. Shield keeps protecting this tab.</string>
    <string name="inspector_empty">No requests yet. Use Reload page to see a page load from the start.</string>
    <string name="inspector_party_first">first-party</string>
    <string name="inspector_party_third">third-party</string>
    <string name="inspector_party_unknown">party unknown</string>
    <string name="inspector_action_blocked">Blocked</string>
    <string name="inspector_action_replaced">Replaced with a neutral stand-in</string>
    <string name="inspector_action_allowed">Allowed</string>
    <string name="inspector_action_off">Not filtered: Shield is off for this site</string>
    <string name="inspector_action_upgraded">Private tab: upgraded to HTTPS</string>
    <string name="inspector_action_transport_blocked">Private tab: insecure request blocked</string>
    <string name="inspector_action_unavailable">Not filtered: Shield rules unavailable</string>
</resources>'''),
    ]),
    ("tools/release/run_phone_suite.py", [
        ("'bookmark_import','third_party_cookies')", "'bookmark_import','third_party_cookies','request_inspector')"),
    ]),
])
