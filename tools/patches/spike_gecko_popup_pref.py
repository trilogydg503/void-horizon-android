"""Patch: let the GeckoView spike open scripted popups for the popup test.

Gecko's popup blocker (dom.disable_open_during_load) stopped the gesture-less
window.open in /popup-auto.html, so run gkpopup1 never exercised popup
attachment. Spike-only test pref; never a product setting.

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_gecko_popup_pref.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("spike-gecko") / "src" / "main" / "java" / "com" / "voidhorizon" / "spike" / "gecko" / "GeckoSpikeActivity.kt"
OLD = '            "browser.safebrowsing.blockedURIs.enabled" to "false",\n'
NEW = (
    '            "browser.safebrowsing.blockedURIs.enabled" to "false",\n'
    '            // Test-only: allow /popup-auto.html to open its popup without a tap.\n'
    '            "dom.disable_open_during_load" to "false",\n'
)


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    old_n, new_n = OLD.replace("\n", nl), NEW.replace("\n", nl)
    if text.count(new_n) == 1:
        print(f"already applied: {TARGET}")
        return 0
    count = text.count(old_n)
    if count != 1:
        print(f"ABORT: anchor matched {count} times, expected 1")
        return 1
    text = text.replace(old_n, new_n, 1)
    fd, tmp = tempfile.mkstemp(dir=TARGET.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, TARGET)
    except OSError as exc:
        if os.path.exists(tmp):
            os.remove(tmp)
        print(f"WRITE FAILED: {TARGET}: {exc}")
        return 1
    print(f"patched {TARGET}: 1 hunk(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
