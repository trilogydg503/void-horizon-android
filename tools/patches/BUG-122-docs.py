"""BUG-122 documentation: choosing a phone when several are plugged in."""
from patch_support import apply

apply([
    ("AGENTS.md", [
        ("| Multiple devices | Reuse a previously authorized target if present; otherwise owner identifies the target |",
         "| Multiple devices | Normal: both of the owner's phones may be plugged in. Choose by model with `tools\\device\\phone.py` (below) |"),
        ('''Keep serials out of committed documents, scripts and test output.
''', '''Keep serials out of committed documents, scripts and test output.

`python tools\\device\\phone.py` picks the phone by model name (BUG-122). Debug, canary and spike tools
always use the test phone (`TEST_PHONE` in that file) and refuse any other. Tools for the daily app need
a choice when several phones are ready. Gradle's install, uninstall and connected-test tasks refuse to
run until `ANDROID_SERIAL` is set, because Gradle otherwise uses every connected phone:

```powershell
python tools\\device\\phone.py --list
$env:ANDROID_SERIAL = python tools\\device\\phone.py --test
$env:ANDROID_SERIAL = python tools\\device\\phone.py --phone "Pixel 10"
Remove-Item Env:ANDROID_SERIAL
```
'''),
    ]),
    ("CLAUDE.md", [
        ("| more than one device | Ambiguous target | 🛑 Human gate: owner names the target; then use `$env:ANDROID_SERIAL` or `adb -s` for every command |",
         "| more than one device | Normal: both Pixels may be plugged in | Choose by model: `$env:ANDROID_SERIAL = python tools\\device\\phone.py --test` (or `--phone \"Pixel 10\"`); see AGENTS.md §6. Debug and canary work stays on the test phone |"),
    ]),
    ("README.md", [
        ('''With exactly one phone connected, `installDebug` installs over the existing
app and **keeps its data**. With more than one device, set the target first:
`$env:ANDROID_SERIAL = "<serial>"`. Never uninstall''', '''Choose the phone first, even with only one plugged in; `installDebug` and the connected tests refuse
to run without it (BUG-122), because Gradle would otherwise use every connected phone:

```powershell
$env:ANDROID_SERIAL = python tools\\device\\phone.py --test
```

`installDebug` then installs over the existing app and **keeps its data**. The scripts under `tools\\`
find the test phone themselves, so several phones can stay plugged in. Never uninstall'''),
    ]),
    ("INSTALL.md", [
        ("### A2. Check that the PC sees exactly one device\n", "### A2. Choose the device\n"),
        ('''cd "C:\\void horizon android"
$adb = "$env:LOCALAPPDATA\\Android\\Sdk\\platform-tools\\adb.exe"
& $adb devices -l
''', '''cd "C:\\void horizon android"
$adb = "$env:LOCALAPPDATA\\Android\\Sdk\\platform-tools\\adb.exe"
python tools\\device\\phone.py --list
$env:ANDROID_SERIAL = python tools\\device\\phone.py --phone "Pixel 10"
'''),
        ('''| `devices -l` shows | What to do |''', '''Put the model you want to install on in the fourth line. Several phones can be plugged in at the same
time; every later `adb` command in this window goes only to the one you named.

| The list shows | What to do |'''),
        ("| one line ending in `device` | Ready.", "| your model with `device` | Ready."),
        ('''| two or more devices | Pick the target. Copy its serial (the first column) and run `$env:ANDROID_SERIAL = "<serial>"` in the same window. Every later `adb` command then goes to that device only. |''',
         '''| two phones of the same model | Run `& $adb devices -l`, copy the right serial (the first column) and set `$env:ANDROID_SERIAL = "<serial>"`. |'''),
        ("| Several devices are connected | Set `$env:ANDROID_SERIAL` as in step A2. |",
         "| Several devices are connected and none is chosen | Choose one with `--phone` as in step A2. |"),
    ]),
])
