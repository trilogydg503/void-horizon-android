"""Patch: owner policy item 1 — turn off add-on settings and password recipes syncs.

Owner decision 2026-10-12: keep GPU blocklist + both webcompat lists; turn
off add-on blocklist, add-on settings and password-manager fixes.

Gecko source (firefox main, 2026-10-12):
  AddonManager.sys.mjs  AMRemoteSettings.init() returns early when
                        extensions.remoteSettings.disabled is true
                        -> stops the main/addons-manager-settings sync.
  all.js                signon.recipes.remoteRecipes.enabled (default true)
                        -> stops the main/password-recipes sync.
  Blocklist.sys.mjs     extensions.blocklist.enabled=false would ALSO disable
                        GfxBlocklistRS (line 494), i.e. the GPU blocklist the
                        owner keeps. No separate switch exists for
                        blocklists/addons-bloomfilters, so it is NOT set here
                        (documented as GAP-GK-4).

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_gecko_addon_password_off.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("spike-gecko") / "src" / "main" / "java" / "com" / "voidhorizon" / "spike" / "gecko" / "GeckoSpikeActivity.kt"
OLD = '            "browser.safebrowsing.downloads.remote.enabled" to "false",\n'
NEW = (
    '            "browser.safebrowsing.downloads.remote.enabled" to "false",\n'
    '            // Owner policy item 1: add-on settings + password recipes syncs off.\n'
    '            // extensions.blocklist.enabled stays on: it also gates the GPU blocklist (GAP-GK-4).\n'
    '            "extensions.remoteSettings.disabled" to "true",\n'
    '            "signon.recipes.remoteRecipes.enabled" to "false",\n'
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
