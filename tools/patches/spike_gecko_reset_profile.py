"""Patch: per-run Gecko network log and optional spike-profile reset.

To find out what GeckoView downloads on its own on first run (~11.7 MB seen
by netstats for the spike UID), the spike must be able to start from a fresh
Gecko profile with logging on:

- Always delete the previous gecko-net.log* before GeckoRuntime starts, so
  each run's log contains only that run.
- `--ez reset_profile true` deletes ONLY this spike app's own Gecko profile
  (filesDir/mozilla) before the runtime starts. Never used by the product.

Preflights every hunk; already-applied is a no-op; mixed or unknown state
aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_gecko_reset_profile.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("spike-gecko") / "src" / "main" / "java" / "com" / "voidhorizon" / "spike" / "gecko" / "GeckoSpikeActivity.kt"

HUNKS = [
    (
        "        val rt = runtime(this)\n"
        "        Log.i(TAG, \"ENGINE gecko=",
        "        if (sharedRuntime == null) {\n"
        "            // Per-run network log: drop the previous run's file before Gecko opens a new one.\n"
        "            filesDir.listFiles { f -> f.name.startsWith(\"gecko-net.log\") }?.forEach { it.delete() }\n"
        "            if (intent.getBooleanExtra(EXTRA_RESET_PROFILE, false)) {\n"
        "                // Spike sandbox only: delete this spike app's own Gecko profile.\n"
        "                val deleted = File(filesDir, \"mozilla\").deleteRecursively()\n"
        "                Log.i(TAG, \"RESET_PROFILE spike gecko profile deleted=$deleted\")\n"
        "            }\n"
        "        }\n"
        "        val rt = runtime(this)\n"
        "        Log.i(TAG, \"ENGINE gecko=",
    ),
    (
        "        const val EXTRA_FRESH = \"fresh\"\n",
        "        const val EXTRA_FRESH = \"fresh\"\n"
        "        const val EXTRA_RESET_PROFILE = \"reset_profile\"\n",
    ),
]


def plan(text, nl):
    states = []
    for old, new in HUNKS:
        old_n, new_n = old.replace("\n", nl), new.replace("\n", nl)
        done = text.count(new_n)
        if done == 1:
            states.append("applied")
            continue
        if done > 1:
            raise SystemExit(f"ABORT: replacement found {done} times: {new.strip()[:60]!r}")
        count = text.count(old_n)
        if count != 1:
            raise SystemExit(f"ABORT: anchor matched {count} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    if all(s == "applied" for s in states):
        return None
    if any(s == "applied" for s in states):
        raise SystemExit(f"ABORT: partially applied ({states}); refusing mixed state")
    for old, new in HUNKS:
        text = text.replace(old.replace("\n", nl), new.replace("\n", nl), 1)
    return text


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    try:
        new_text = plan(text, nl)
    except SystemExit as exc:
        print(exc)
        return 1
    if new_text is None:
        print(f"already applied: {TARGET}")
        return 0
    fd, tmp = tempfile.mkstemp(dir=TARGET.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_text)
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
