"""Patch: owner policy — Safe Browsing off by default in the GeckoView spike.

Owner decision 2026-10-12: GeckoView engine; keep certificate revocation and
Gecko tracker lists; Safe Browsing off by default (later a visible opt-in).

ContentBlocking.SafeBrowsing.NONE did not stop a Safe Browsing v5 list update
to safebrowsing.googleapis.com (run gkfirst1, GAP-GK-2). Gecko source
(firefox main, 2026-10-12):
  all.js:               browser.safebrowsing.provider.google5.enabled = true
  all.js:               browser.safebrowsing.downloads.remote.enabled = true
  geckoview-prefs.js:   browser.safebrowsing.features.{malware,phishing,harmfuladdon}.update = true
Tracker features (trackingProtection, cryptomining, fingerprinting,
trackingAnnotation) are left as they are, per the owner's decision.

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_gecko_safebrowsing_off.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("spike-gecko") / "src" / "main" / "java" / "com" / "voidhorizon" / "spike" / "gecko" / "GeckoSpikeActivity.kt"
OLD = '            "browser.safebrowsing.blockedURIs.enabled" to "false",\n'
NEW = (
    '            "browser.safebrowsing.blockedURIs.enabled" to "false",\n'
    '            // Owner policy: Safe Browsing off by default (GAP-GK-2). Tracker-list updates stay on.\n'
    '            "browser.safebrowsing.provider.google5.enabled" to "false",\n'
    '            "browser.safebrowsing.features.malware.update" to "false",\n'
    '            "browser.safebrowsing.features.phishing.update" to "false",\n'
    '            "browser.safebrowsing.features.harmfuladdon.update" to "false",\n'
    '            "browser.safebrowsing.downloads.remote.enabled" to "false",\n'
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
