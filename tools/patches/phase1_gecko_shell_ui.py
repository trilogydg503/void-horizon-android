"""Patch: Phase 1 slice 1 UI wiring — replace the foundation screen with the browser shell.

- strings.xml: drop the Phase 0 "no engine" strings; add browser-shell strings
  (address bar, navigation labels for TalkBack, truthful Shield states,
  notices for .onion/.i2p, blocked schemes, missing search provider, crashes).
- MainActivity.kt: host BrowserScreen (ui/BrowserScreen.kt) with the
  Application-owned engine and tab; remove FoundationScreen.
- FoundationLaunchTest.kt: the app now requests exactly INTERNET; the launch
  test checks the address bar and Shield status instead of the old screen.

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\phase1_gecko_shell_ui.py
"""
import os
import sys
import tempfile
from pathlib import Path

MAIN = Path("app") / "src" / "main"
STRINGS = MAIN / "res" / "values" / "strings.xml"
ACTIVITY = MAIN / "java" / "com" / "voidhorizon" / "browser" / "MainActivity.kt"
TEST = Path("app") / "src" / "androidTest" / "java" / "com" / "voidhorizon" / "browser" / "FoundationLaunchTest.kt"

NEW_STRINGS = """    <string name="foundation_note">Type an address to start. Nothing loads, and nothing you type leaves the phone, until you press Go.</string>
    <string name="address_hint">Enter a web address</string>
    <string name="cd_address_bar">Address bar</string>
    <string name="cd_back">Back</string>
    <string name="cd_forward">Forward</string>
    <string name="cd_reload">Reload</string>
    <string name="cd_stop">Stop loading</string>
    <string name="action_go">Go</string>
    <string name="shield_starting">Horizon Shield is starting…</string>
    <string name="shield_active_none">Horizon Shield is attached, but no filter lists are installed yet, so it blocks nothing.</string>
    <string name="shield_active_test">Horizon Shield: debug test rules only (%1$d) — blocks test-fixture requests, not real ads.</string>
    <string name="shield_active_rules">Horizon Shield is on — %1$s</string>
    <string name="shield_failed">Horizon Shield failed to start (%1$s). Pages won\\'t load until you retry or choose to browse without protection.</string>
    <string name="shield_retry">Retry Shield</string>
    <string name="shield_continue">Browse without Shield</string>
    <string name="shield_unprotected">Browsing without Horizon Shield — your choice. Retry to turn protection back on.</string>
    <string name="waiting_for_shield">Waiting for Horizon Shield before loading the page…</string>
    <string name="notice_onion">.onion addresses are on the Tor network. VOID HORIZON is a clear-web browser — open this in a Tor browser.</string>
    <string name="notice_i2p">.i2p addresses are on the I2P network. VOID HORIZON is a clear-web browser — open this in an I2P browser.</string>
    <string name="notice_external">This page tried to open another app (%1$s:). VOID HORIZON doesn\\'t open other apps yet.</string>
    <string name="notice_unsupported">VOID HORIZON only opens http and https addresses (%1$s: was not opened).</string>
    <string name="notice_no_search">Search isn\\'t set up yet, so nothing was sent. Enter a web address such as example.com.</string>
    <string name="notice_crashed">This page stopped working. Nothing will reload or play until you tap Reload.</string>
    <string name="notice_dismiss">Dismiss</string>
"""

PATCHES = [
    (
        STRINGS,
        [
            (
                "    <string name=\"foundation_status\">Phase 0 foundation build. No browsing engine is attached yet, so this build loads no web content and makes no network requests.</string>\n"
                "    <string name=\"shield_status\">Horizon Shield: not active in this build.</string>\n",
                NEW_STRINGS,
            ),
        ],
    ),
    (
        ACTIVITY,
        [
            (
                "import androidx.activity.enableEdgeToEdge\n"
                "import androidx.compose.foundation.layout.Arrangement\n"
                "import androidx.compose.foundation.layout.Column\n"
                "import androidx.compose.foundation.layout.fillMaxSize\n"
                "import androidx.compose.foundation.layout.padding\n"
                "import androidx.compose.foundation.layout.safeDrawingPadding\n"
                "import androidx.compose.foundation.rememberScrollState\n"
                "import androidx.compose.foundation.verticalScroll\n"
                "import androidx.compose.material3.MaterialTheme\n"
                "import androidx.compose.material3.Surface\n"
                "import androidx.compose.material3.Text\n"
                "import androidx.compose.runtime.Composable\n"
                "import androidx.compose.ui.Modifier\n"
                "import androidx.compose.ui.graphics.toArgb\n"
                "import androidx.compose.ui.platform.testTag\n"
                "import androidx.compose.ui.res.stringResource\n"
                "import androidx.compose.ui.semantics.heading\n"
                "import androidx.compose.ui.semantics.semantics\n"
                "import androidx.compose.ui.text.font.FontWeight\n"
                "import androidx.compose.ui.tooling.preview.Preview\n"
                "import androidx.compose.ui.unit.dp\n"
                "import com.voidhorizon.browser.ui.theme.VoidHorizonTheme\n",
                "import androidx.activity.enableEdgeToEdge\n"
                "import androidx.compose.ui.graphics.toArgb\n"
                "import com.voidhorizon.browser.ui.BrowserScreen\n"
                "import com.voidhorizon.browser.ui.theme.VoidHorizonTheme\n",
            ),
            (
                "        val versionName = packageManager.getPackageInfo(packageName, 0).versionName ?: \"?\"\n"
                "        setContent {\n"
                "            VoidHorizonTheme {\n"
                "                FoundationScreen(versionName = versionName)\n"
                "            }\n"
                "        }\n",
                "        val versionName = packageManager.getPackageInfo(packageName, 0).versionName ?: \"?\"\n"
                "        val app = application as VoidHorizonApp\n"
                "        val engine = app.engine()\n"
                "        val tab = app.tab()\n"
                "        setContent {\n"
                "            VoidHorizonTheme {\n"
                "                BrowserScreen(engine = engine, tab = tab, versionName = versionName)\n"
                "            }\n"
                "        }\n",
            ),
            (
                "\n"
                "@Composable\n"
                "fun FoundationScreen(versionName: String) {\n",
                "\n"
                "@Composable\n"
                "fun FoundationScreen_REMOVED_MARKER(versionName: String) {\n",
            ),
        ],
    ),
    (
        TEST,
        [
            (
                "    fun launcherActivityShowsBrandAndHonestShieldState() {\n"
                "        compose.onNodeWithTag(\"app_name\").assertIsDisplayed()\n"
                "        compose.onNodeWithTag(\"shield_status\").assertIsDisplayed()\n"
                "    }\n",
                "    fun launcherActivityShowsAddressBarAndHonestShieldState() {\n"
                "        compose.onNodeWithTag(\"address_bar\").assertIsDisplayed()\n"
                "        compose.onNodeWithTag(\"shield_status\").assertIsDisplayed()\n"
                "        compose.onNodeWithTag(\"app_name\").assertIsDisplayed()\n"
                "    }\n",
            ),
            (
                "    fun scaffoldRequestsNoPermissions() {\n",
                "    fun appRequestsOnlyInternet() {\n",
            ),
            (
                "        assertTrue(\"unexpected permissions: $requested\", requested.isEmpty())\n",
                "        assertEquals(\"unexpected permissions: $requested\", listOf(\"android.permission.INTERNET\"), requested)\n",
            ),
        ],
    ),
]

# The FoundationScreen composable (and its preview) is removed after the
# hunks above: everything from the marker line to the end of the file.
REMOVE_FROM = "\n@Composable\nfun FoundationScreen_REMOVED_MARKER(versionName: String) {\n"


def plan(path, hunks, text):
    nl = "\r\n" if "\r\n" in text else "\n"
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", nl), new.replace("\n", nl)
        done = text.count(new_n)
        if done == 1 and text.count(old_n) == 0:
            states.append("applied")
            continue
        count = text.count(old_n)
        if count != 1:
            raise SystemExit(f"ABORT: {path}: anchor matched {count} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    return states, nl


def apply(path, hunks, text, nl):
    for old, new in hunks:
        text = text.replace(old.replace("\n", nl), new.replace("\n", nl), 1)
    return text


def write_atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def activity_already_done(text):
    return "BrowserScreen(engine = engine, tab = tab, versionName = versionName)" in text and "FoundationScreen" not in text


def main():
    staged = []
    for path, hunks in PATCHES:
        if not path.is_file():
            print(f"ABORT: missing {path}")
            return 1
        text = path.read_bytes().decode("utf-8")
        if path == ACTIVITY and activity_already_done(text):
            staged.append((path, None, len(hunks)))
            continue
        try:
            states, nl = plan(path, hunks, text)
        except SystemExit as exc:
            print(exc)
            return 1
        if all(s == "applied" for s in states):
            staged.append((path, None, len(hunks)))
            continue
        if any(s == "applied" for s in states):
            print(f"ABORT: {path}: partially applied ({states}); refusing mixed state")
            return 1
        new_text = apply(path, hunks, text, nl)
        if path == ACTIVITY:
            marker = REMOVE_FROM.replace("\n", nl)
            if new_text.count(marker) != 1:
                print(f"ABORT: {path}: FoundationScreen block not found exactly once")
                return 1
            new_text = new_text[: new_text.index(marker)] + nl
            if "FoundationScreen" in new_text:
                print(f"ABORT: {path}: FoundationScreen still referenced after removal")
                return 1
        staged.append((path, new_text, len(hunks)))

    changed = 0
    for path, new_text, n in staged:
        if new_text is None:
            print(f"already applied: {path}")
            continue
        try:
            write_atomic(path, new_text)
        except OSError as exc:
            print(f"WRITE FAILED: {path}: {exc}")
            return 1
        changed += 1
        print(f"patched {path}: {n} hunk(s)")
    print(f"{changed} file(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
