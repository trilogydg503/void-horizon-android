"""Patch: make the launch test independent of test order.

All instrumented tests share one Application (and so one tab). After another
test loads a page, the New Tab panel (tag app_name) is correctly gone, so the
launch test only expects it while the tab has not started.

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\phase1_launch_test_order.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("app") / "src" / "androidTest" / "java" / "com" / "voidhorizon" / "browser" / "FoundationLaunchTest.kt"
OLD = "        compose.onNodeWithTag(\"app_name\").assertIsDisplayed()\n"
NEW = (
    "        // Tests share one Application/tab: the New Tab panel shows only until a page is requested.\n"
    "        if (!(compose.activity.application as VoidHorizonApp).tab().started) {\n"
    "            compose.onNodeWithTag(\"app_name\").assertIsDisplayed()\n"
    "        }\n"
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
    if text.count(old_n) != 1:
        print(f"ABORT: anchor matched {text.count(old_n)} times, expected 1")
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
