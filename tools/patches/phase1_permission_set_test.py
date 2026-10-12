"""Patch: instrumented test asserts the exact permission set with GeckoView.

GeckoView 158's manifest merges three normal (install-time, no prompt)
permissions into the app: ACCESS_NETWORK_STATE, WAKE_LOCK (media keeps
playing with the screen off — Audio is King) and MODIFY_AUDIO_SETTINGS
(media/WebRTC audio routing). The test pins the exact set so any new
permission — especially a dangerous/runtime one — fails the build's
device tests until reviewed.

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\phase1_permission_set_test.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("app") / "src" / "androidTest" / "java" / "com" / "voidhorizon" / "browser" / "FoundationLaunchTest.kt"

HUNKS = [
    (
        "    fun appRequestsOnlyInternet() {\n",
        "    fun appRequestsOnlyTheReviewedPermissionSet() {\n",
    ),
    (
        "        assertEquals(\"unexpected permissions: $requested\", listOf(\"android.permission.INTERNET\"), requested)\n",
        "        // INTERNET is ours; the other three are merged from GeckoView and are normal (no prompt).\n"
        "        val reviewed = setOf(\n"
        "            \"android.permission.INTERNET\",\n"
        "            \"android.permission.ACCESS_NETWORK_STATE\",\n"
        "            \"android.permission.WAKE_LOCK\",\n"
        "            \"android.permission.MODIFY_AUDIO_SETTINGS\",\n"
        "        )\n"
        "        assertEquals(\"unexpected permissions: $requested\", reviewed, requested.toSet())\n",
    ),
]


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    states = []
    for old, new in HUNKS:
        old_n, new_n = old.replace("\n", nl), new.replace("\n", nl)
        if text.count(new_n) == 1 and text.count(old_n) == 0:
            states.append("applied")
            continue
        if text.count(old_n) != 1:
            print(f"ABORT: anchor matched {text.count(old_n)} times, expected 1: {old.strip()[:60]!r}")
            return 1
        states.append("pending")
    if all(s == "applied" for s in states):
        print(f"already applied: {TARGET}")
        return 0
    if any(s == "applied" for s in states):
        print(f"ABORT: partially applied ({states}); refusing mixed state")
        return 1
    for old, new in HUNKS:
        text = text.replace(old.replace("\n", nl), new.replace("\n", nl), 1)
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
    print(f"patched {TARGET}: {len(HUNKS)} hunk(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
