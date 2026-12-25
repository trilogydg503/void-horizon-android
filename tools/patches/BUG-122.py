"""BUG-122: every device tool picks its phone by model, so several phones can be plugged in.

Tools either demanded exactly one phone, demanded a hand-copied serial, or called adb with no
serial at all; Gradle's install and phone-test tasks used every connected phone. They now ask
tools/device/phone.py, and Gradle refuses those tasks until ANDROID_SERIAL names one phone.

Each replacement is (old, new, exact count). All files are checked before any is written.
"""
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def pick(package, name="$serial"):
    return (name + ' = python (Join-Path $PSScriptRoot "..\\device\\phone.py") --package ' + package + '\n'
            'if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }')


NEEDS_SERIAL = 'if (-not $env:ANDROID_SERIAL) { throw "Set `$env:ANDROID_SERIAL to the target phone first." }'
SHELL = ("& $adb shell", "& $adb -s $serial shell")
FALLBACK_ADB = '''    $adb = Join-Path $env:LOCALAPPDATA "Android\\Sdk\\platform-tools\\adb.exe"
}
'''
PY_PATH = "sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'device'))\nfrom phone import PhoneError, select  # noqa: E402\n"
PY_READY = """    rows = subprocess.check_output([str(ADB), 'devices', '-l'], text=True)
    ready = re.findall(r'^(\\S+)\\s+device\\b', rows, re.M)
    if len(ready) != 1:
        raise SystemExit('Exactly one authorized phone required')
"""
PY_SELECT = """    try:
        serial = select(PACKAGE, adb=ADB)
    except PhoneError as error:
        raise SystemExit(f'REFUSED: {error}')
"""

PATCHES = {
    "build.gradle.kts": [
        ("    alias(libs.plugins.kotlin.compose) apply false\n}\n",
         "    alias(libs.plugins.kotlin.compose) apply false\n}\n"
         "\n"
         "// BUG-122: without ANDROID_SERIAL these tasks use every connected phone, so the debug app would also\n"
         "// land on (or be removed from) a phone that only has the daily app.\n"
         "subprojects {\n"
         "    tasks.matching { task -> listOf(\"install\", \"uninstall\", \"connected\", \"device\").any(task.name::startsWith) }.configureEach {\n"
         "        doFirst {\n"
         "            check(!System.getenv(\"ANDROID_SERIAL\").isNullOrBlank()) {\n"
         "                \"Choose the phone first: \\$env:ANDROID_SERIAL = python tools\\\\device\\\\phone.py --test\"\n"
         "            }\n"
         "        }\n"
         "    }\n"
         "}\n", 1),
    ],
    "tools/canary/Invoke-YouTubeCanary.ps1": [
        ('''# --- Device check (AGENTS.md section 6): exactly one authorized device --------------------
$rows = & $adb devices -l | Select-Object -Skip 1 | Where-Object { $_.Trim() }
$ready = @($rows | Where-Object { ($_ -split "\\s+")[1] -eq "device" })
if ($ready.Count -ne 1) {
    Write-Output "BLOCKED - HUMAN GATE: need exactly one authorized phone (found $($ready.Count); states: $(($rows | ForEach-Object { ($_ -split '\\s+')[1] }) -join ', '))."
    Write-Output "Plug in and unlock the phone, accept USB debugging, then rerun."
    exit 5
}
$serial = ($ready[0] -split "\\s+")[0]
''', '''# --- Device check (AGENTS.md section 6): the test phone, whatever else is plugged in (BUG-122) ---
$serial = python (Join-Path $PSScriptRoot "..\\device\\phone.py") --package $Package
if ($LASTEXITCODE -ne 0) {
    Write-Output "BLOCKED - HUMAN GATE: the test phone is not ready (reason above)."
    Write-Output "Plug in and unlock the phone, accept USB debugging, then rerun."
    exit 5
}
''', 1),
    ],
    "tools/canary/Test-ListFallbackAfterUpdate.ps1": [
        (NEEDS_SERIAL, pick("$Package"), 1), (*SHELL, 16),
        ("& $adb logcat", "& $adb -s $serial logcat", 1), ("& $adb install", "& $adb -s $serial install", 1),
        ("& $adb pull", "& $adb -s $serial pull", 1),
    ],
    "tools/fixtures/Send-AppInput.ps1": [
        (FALLBACK_ADB, FALLBACK_ADB + pick("$Package") + "\n", 1), (*SHELL, 4),
    ],
    "tools/fixtures/Show-MediaSession.ps1": [
        (FALLBACK_ADB, FALLBACK_ADB + pick("$Package") + "\n", 1), (*SHELL, 1),
    ],
    "tools/fixtures/Test-SessionRestore.ps1": [
        ("    Uses only the selected ANDROID_SERIAL. Never", "    Uses only the test phone (tools\\device\\phone.py). Never", 1),
        ("if (-not $env:ANDROID_SERIAL) { throw 'Set ANDROID_SERIAL to the authorized USB phone first' }\n"
         "$vhPackage = 'com.voidhorizon.browser.debug'",
         "$vhPackage = 'com.voidhorizon.browser.debug'\n" + pick("$vhPackage", "$vhSerial"), 1),
        ("[0] -eq $env:ANDROID_SERIAL -and", "[0] -eq $vhSerial -and", 1),
        ("& $vhAdb shell", "& $vhAdb -s $vhSerial shell", 13),
    ],
    "tools/fixtures/Test-PrivateTabs.ps1": [
        ("if (-not $env:ANDROID_SERIAL) { throw 'Set ANDROID_SERIAL to the selected USB phone' }",
         pick("com.voidhorizon.browser.debug", "$vhSerial"), 1),
        ("[0] -eq $env:ANDROID_SERIAL -and", "[0] -eq $vhSerial -and", 1),
        ("& $vhAdb -s $env:ANDROID_SERIAL ", "& $vhAdb -s $vhSerial ", 15),
    ],
    "tools/perf/Measure-Performance.ps1": [
        ("    Targets only $env:ANDROID_SERIAL (USB, unlocked)", "    Targets one phone (USB, unlocked): $env:ANDROID_SERIAL, else tools\\device\\phone.py's choice,", 1),
        ("    $env:ANDROID_SERIAL = '<serial>'\n", "", 1),
        ("if (-not $env:ANDROID_SERIAL) { throw 'Set ANDROID_SERIAL to the authorized USB phone first' }\n", "", 1),
        ("$vhSerial = $env:ANDROID_SERIAL\n",
         "$vhSerial = if ($env:ANDROID_SERIAL) { $env:ANDROID_SERIAL } else { python (Join-Path $PSScriptRoot '..\\device\\phone.py') --package $Package }\n"
         "if (-not $vhSerial) { throw 'No phone selected; the reason is printed above.' }\n", 1),
    ],
    "tools/spike/Get-AppPss.ps1": [
        ("Requires $env:ANDROID_SERIAL.", "Phone: tools\\device\\phone.py.", 1),
        (NEEDS_SERIAL, pick("$Package"), 1), (*SHELL, 1),
    ],
    "tools/spike/Get-UidTraffic.ps1": [(NEEDS_SERIAL, pick("$Package"), 1), (*SHELL, 2)],
    "tools/spike/Invoke-AppCase.ps1": [
        ("debug app installed, $env:ANDROID_SERIAL set.", "debug app installed on the test phone.", 1),
        (NEEDS_SERIAL, pick("$Package"), 1), (*SHELL, 6), ("& $adb logcat", "& $adb -s $serial logcat", 1),
    ],
    "tools/spike/Invoke-SpikeCase.ps1": [
        (NEEDS_SERIAL, pick("$Package"), 1), (*SHELL, 2), ("& $adb logcat", "& $adb -s $serial logcat", 1),
        ("& $adb @startArgs", "& $adb -s $serial @startArgs", 1),
    ],
    "tools/spike/Watch-UidSockets.ps1": [(NEEDS_SERIAL, pick("$Package"), 1), (*SHELL, 5)],
    "tools/fixtures/check_background_chain.py": [
        ("import subprocess\nimport threading\n", "import subprocess\nimport sys\nimport threading\n", 1),
        ("from shield_fixture_server import serve\n", PY_PATH.replace("'", '"') + "from shield_fixture_server import serve\n", 1),
        ('''    devices = re.findall(r"^(\\S+)\\s+device\\b", subprocess.check_output([str(ADB), "devices", "-l"], text=True), re.M)
    if len(devices) != 1:
        raise SystemExit("REFUSED: exactly one authorized device required")
''', PY_SELECT.replace("'", '"'), 1),
        ('"-s", devices[0], ', '"-s", serial, ', 2),
    ],
    "tools/fixtures/watch_media_handoff.py": [
        ("import subprocess\nimport threading\nimport time\nfrom pathlib import Path\n",
         "import subprocess\nimport sys\nimport threading\nimport time\nfrom pathlib import Path\n\n" + PY_PATH.replace("'", '"'), 1),
        ('    out.mkdir(parents=True)\n', PY_SELECT.replace("'", '"') + '    out.mkdir(parents=True)\n', 1),
        ('[str(ADB), "shell", ', '[str(ADB), "-s", serial, "shell", ', 1),
        ('[str(ADB), "logcat", ', '[str(ADB), "-s", serial, "logcat", ', 1),
    ],
    "tools/release/check_bookmark_guard_refusal.py": [
        ("import re\nimport subprocess\n", "import re\nimport subprocess\nimport sys\n\n" + PY_PATH, 1),
        (PY_READY, PY_SELECT, 1), ("'-s', ready[0], ", "'-s', serial, ", 3),
    ],
    "tools/release/resolve_bookmark_guard.py": [
        ("import re\nimport subprocess\n", "import re\nimport subprocess\nimport sys\n\n" + PY_PATH, 1),
        (PY_READY, PY_SELECT, 1), ("'-s', ready[0], ", "'-s', serial, ", 2),
    ],
    "tools/release/run_phone_suite.py": [
        ("from phone_results import result_snapshot, capture_results\n",
         "from phone_results import result_snapshot, capture_results\n" + PY_PATH, 1),
        ("    out.mkdir(parents=True)\n    rows = subprocess.check_output([str(ADB), 'devices', '-l'], text=True)\n"
         "    devices = re.findall(r'^(\\S+)\\s+device\\b', rows, re.M)\n"
         "    require(len(devices) == 1, 'Exactly one authorized phone required')\n",
         PY_SELECT + "    out.mkdir(parents=True)\n", 1),
        ("ANDROID_SERIAL=devices[0]", "ANDROID_SERIAL=serial", 1), ("'-s', devices[0], ", "'-s', serial, ", 1),
        ("re.escape(devices[0])", "re.escape(serial)", 1),
    ],
    "tools/release/release_acceptance.py": [
        ("import zipfile\nfrom pathlib import Path\n",
         "import zipfile\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parents[1] / \"device\"))\n"
         "from phone import PhoneError, choose  # noqa: E402\n", 1),
        ("def select_serial(adb, run=subprocess.run, environ=os.environ):",
         "def select_serial(adb, run=subprocess.run, environ=os.environ, package=RELEASE):", 1),
        ('''    rows = [line.split() for line in result.stdout.decode("utf-8", errors="replace").splitlines()[1:] if line.strip()]
    ready = [r[0] for r in rows if len(r) > 1 and r[1] == "device"]
    wanted = environ.get("ANDROID_SERIAL")
    if wanted:
        require(wanted in ready, "ANDROID_SERIAL is not an authorized, online device")
        return wanted
    require(len(ready) == 1, f"Exactly one authorized device required ({len(ready)} ready); set ANDROID_SERIAL")
    return ready[0]
''', '''    try:
        return choose(result.stdout.decode("utf-8", errors="replace"), package, environ.get("ANDROID_SERIAL"))
    except PhoneError as error:
        raise Failure(str(error))
''', 1),
        ("select_serial(adb, runner), runner)", "select_serial(adb, runner, package=package), runner)", 1),
    ],
    "tools/release/release_ui_smoke.py": [
        ("select_serial(args.adb)", "select_serial(args.adb,package=args.package)", 1),
    ],
    "tools/release/test_phone_suite_results.py": [
        ("FAKE device model:Fixture\\n", "OTHER device model:Pixel_10\\nFAKE device model:Pixel_9a\\n", 2),
    ],
}


def main():
    plans, states = [], set()
    for relative, hunks in PATCHES.items():
        path = ROOT / relative
        text = path.read_bytes().decode("utf-8")
        newline = "\r\n" if "\r\n" in text else "\n"
        for old, new, count in hunks:
            old, new = old.replace("\n", newline), new.replace("\n", newline)
            overlap = new.count(old)  # new text may keep the anchor (insertions)
            if text.count(old) == count and (not new or text.count(new) == 0):
                states.add("pending")
                text = text.replace(old, new)
            elif text.count(old) == overlap * count and (not new or text.count(new) == count):
                states.add("applied")
            else:
                raise SystemExit(f"ABORT {relative}: expected {count}, found {text.count(old)} old / "
                                 f"{text.count(new) if new else '-'} new: {old[:70]!r}")
        plans.append((path, text))
    if len(states) != 1:
        raise SystemExit("ABORT: mixed applied/pending states; nothing written")
    if states == {"applied"}:
        print("Already applied; all targets verified, no writes")
        return
    for path, text in plans:
        handle, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as output:
            output.write(text)
        os.replace(temporary, path)
        print(f"Patched {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
