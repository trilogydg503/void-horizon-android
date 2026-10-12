"""Patch: switch Horizon Shield to the Ghostery adblocker engine (owner decision A, 2026-10-12).

- app/src/main/assets/shield/manifest.json: version 0.2.0, description, and a
  document_start content script (all frames) for cosmetic filtering.
- strings.xml / BrowserScreen.kt: the Shield strip states the real rule set
  and rule count; the "pipeline-test" wording is gone (debug builds now run the
  real lists plus fixture rules).
- EngineStartupTest.kt: expects the debug engine (real lists + fixture rules).
- .gitignore: tools/shield/node_modules/.
- tools/fixtures/shield_fixture_server.py: /engine.html — an @@ exception
  request and a cosmetic-hiding self-report (the page fetches
  /ok/cosmetic-report?state=hidden|visible so the server log shows the result).
- tools/spike/Invoke-SpikeCase.ps1: allow the new "engine" case.

The old rules.json files are deleted separately with git rm (engine.bin and
engine-info.json replace them).

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\shield_ghostery_engine.py
"""
import os
import sys
import tempfile
from pathlib import Path

PKG = Path("app") / "src" / "main" / "java" / "com" / "voidhorizon" / "browser"

PATCHES = [
    (
        Path("app") / "src" / "main" / "assets" / "shield" / "manifest.json",
        [
            ('  "version": "0.1.0",\n', '  "version": "0.2.0",\n'),
            (
                '  "description": "VOID HORIZON built-in content blocker. Filter engine pending owner decision (docs/FILTER-ENGINE.md).",\n',
                '  "description": "VOID HORIZON built-in content blocker: Ghostery adblocker engine (MPL-2.0) with bundled EasyList + EasyPrivacy.",\n',
            ),
            (
                '  "incognito": "spanning"\n',
                '  "content_scripts": [\n'
                '    {\n'
                '      "matches": ["<all_urls>"],\n'
                '      "js": ["content.js"],\n'
                '      "run_at": "document_start",\n'
                '      "all_frames": true,\n'
                '      "match_about_blank": true\n'
                '    }\n'
                '  ],\n'
                '  "incognito": "spanning"\n',
            ),
        ],
    ),
    (
        Path("app") / "src" / "main" / "res" / "values" / "strings.xml",
        [
            (
                '    <string name="shield_active_test">Horizon Shield: debug test rules only (%1$d) — blocks test-fixture requests, not real ads.</string>\n'
                '    <string name="shield_active_rules">Horizon Shield is on — %1$s</string>\n',
                '    <string name="shield_active_rules">Horizon Shield is on — %1$s (%2$s rules). Gecko\\\'s own tracker lists and certificate checks are separate.</string>\n',
            ),
        ],
    ),
    (
        PKG / "ui" / "BrowserScreen.kt",
        [
            (
                '        status is ShieldStatus.Active && status.ruleset == "pipeline-test" ->\n'
                '            stringResource(R.string.shield_active_test, status.ruleCount)\n'
                '        status is ShieldStatus.Active -> stringResource(R.string.shield_active_rules, status.ruleset)\n',
                '        status is ShieldStatus.Active ->\n'
                '            stringResource(R.string.shield_active_rules, status.ruleset, "%,d".format(status.ruleCount))\n',
            ),
        ],
    ),
    (
        Path("app") / "src" / "androidTest" / "java" / "com" / "voidhorizon" / "browser" / "EngineStartupTest.kt",
        [
            (
                '    fun shieldAttachesWithDebugPipelineRules() {\n',
                '    fun shieldAttachesWithRealListsPlusDebugFixtureRules() {\n',
            ),
            (
                '        assertEquals("pipeline-test", (status as ShieldStatus.Active).ruleset)\n'
                '        assertEquals(1, status.ruleCount)\n',
                '        assertEquals("EasyList + EasyPrivacy + debug fixture rules", (status as ShieldStatus.Active).ruleset)\n'
                '        assertTrue("too few rules: ${status.ruleCount}", status.ruleCount > 100_000)\n',
            ),
        ],
    ),
    (
        Path(".gitignore"),
        [
            (
                "# Python\n",
                "# Node (tools/shield build)\n"
                "node_modules/\n"
                "\n"
                "# Python\n",
            ),
        ],
    ),
    (
        Path("tools") / "fixtures" / "shield_fixture_server.py",
        [
            (
                '        "/media.html": (\n',
                '        "/engine.html": (\n'
                '            "Engine: exception + cosmetic",\n'
                '            f"<img alt=\'\' src=\'{THIRD}/ads/exception-allowed.gif?{q}&case=engine-exception\'>"\n'
                '            f"<img alt=\'\' src=\'{THIRD}/ads/pixel.gif?{q}&case=engine-blocked\'>"\n'
                '            "<div class=\'ad-banner\' id=\'ad-banner\'>cosmetic target: .ad-banner</div>"\n'
                '            "<p id=\'state\'>checking...</p><script>"\n'
                '            "setTimeout(function(){"\n'
                '            "var el=document.getElementById(\'ad-banner\');"\n'
                '            "var hidden=getComputedStyle(el).display===\'none\';"\n'
                '            "document.getElementById(\'state\').textContent=hidden?\'banner hidden\':\'banner visible\';"\n'
                '            f"fetch(\'{THIRD}/ok/cosmetic-report?{q}&case=cosmetic&state=\'+(hidden?\'hidden\':\'visible\')).catch(function(){{}});"\n'
                '            "},3000);"\n'
                '            "</script>",\n'
                '        ),\n'
                '        "/media.html": (\n',
            ),
        ],
    ),
    (
        Path("tools") / "spike" / "Invoke-SpikeCase.ps1",
        [
            (
                '    [ValidateSet("index", "cold", "popup", "popup-auto", "redirect", "redirect-nav", "ws", "media", "sw")]\n',
                '    [ValidateSet("index", "cold", "popup", "popup-auto", "redirect", "redirect-nav", "ws", "media", "sw", "engine")]\n',
            ),
        ],
    ),
]


def plan(path, hunks, text, nl):
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", nl), new.replace("\n", nl)
        if text.count(new_n) == 1 and (old_n in new_n or text.count(old_n) == 0):
            states.append("applied")
            continue
        if text.count(old_n) != 1:
            raise SystemExit(f"ABORT: {path}: anchor matched {text.count(old_n)} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    return states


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


def main():
    staged = []
    for path, hunks in PATCHES:
        if not path.is_file():
            print(f"ABORT: missing {path}")
            return 1
        text = path.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in text else "\n"
        try:
            states = plan(path, hunks, text, nl)
        except SystemExit as exc:
            print(exc)
            return 1
        if all(s == "applied" for s in states):
            staged.append((path, None, len(hunks)))
            continue
        if any(s == "applied" for s in states):
            print(f"ABORT: {path}: partially applied ({states}); refusing mixed state")
            return 1
        for old, new in hunks:
            text = text.replace(old.replace("\n", nl), new.replace("\n", nl), 1)
        staged.append((path, text, len(hunks)))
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
