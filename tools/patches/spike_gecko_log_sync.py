"""Patch: flush GeckoView spike network logging on every line.

gecko-net.log.moz_log stayed empty: the process is force-stopped between runs
and buffered MOZ_LOG output never reached the file. The `sync` flag writes
each line immediately, so self-initiated hosts become visible.

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_gecko_log_sync.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("spike-gecko") / "src" / "main" / "java" / "com" / "voidhorizon" / "spike" / "gecko" / "GeckoSpikeActivity.kt"
OLD = 'appendLine("  MOZ_LOG: \\"timestamp,nsHostResolver:5,nsHttp:3\\"")\n'
NEW = 'appendLine("  MOZ_LOG: \\"timestamp,sync,nsHostResolver:5,nsHttp:3\\"")\n'


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    old_n, new_n = OLD.replace("\n", nl), NEW.replace("\n", nl)
    if text.count(new_n) == 1 and text.count(old_n) == 0:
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
