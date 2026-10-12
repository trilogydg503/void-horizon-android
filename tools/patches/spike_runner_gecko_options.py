"""Patch: Invoke-SpikeCase.ps1 options for the GeckoView spike.

Adds -Gate (ready|installed|none) and -Private, passed to the activity only
when given, so the WebView spike's command line is unchanged.

Preflights every hunk; already-applied is a no-op; mixed or unknown state
aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_runner_gecko_options.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("tools") / "spike" / "Invoke-SpikeCase.ps1"

HUNKS = [
    (
        "    [switch]$Fresh,\n",
        "    [switch]$Fresh,\n"
        "    [ValidateSet(\"\", \"ready\", \"installed\", \"none\")]\n"
        "    [string]$Gate = \"\",\n"
        "    [switch]$Private,\n",
    ),
    (
        "    \"--ez\", \"fresh\", $Fresh.IsPresent.ToString().ToLower())\n",
        "    \"--ez\", \"fresh\", $Fresh.IsPresent.ToString().ToLower())\n"
        "if ($Gate) { $startArgs += @(\"--es\", \"gate\", $Gate) }\n"
        "if ($Private) { $startArgs += @(\"--ez\", \"private\", \"true\") }\n",
    ),
    (
        "Write-Output \"case=$Case run=$Run sw_client=$SwClient fresh=$($Fresh.IsPresent) pid=$appPid\"\n",
        "Write-Output \"case=$Case run=$Run package=$Package gate=$Gate private=$($Private.IsPresent) sw_client=$SwClient fresh=$($Fresh.IsPresent) pid=$appPid\"\n",
    ),
    (
        "    ForEach-Object { ($_ -replace \"^.*VHSpike\\s*:\\s*\", \"\") -replace \"\\?run=[^& ]*&?\", \"?\" }\n",
        "    ForEach-Object { ($_ -replace \"^.*VHSpike\\s*:\\s*\", \"\") -replace \"\\?run=[^& ]*&?\", \"?\" }\n"
        "Get-Content $logFile | Where-Object { $_ -match \"SHIELD_|LOAD |READY_TIMEOUT|ENGINE\" } |\n"
        "    ForEach-Object { ($_ -replace \"^.*VHSpike\\s*:\\s*\", \"\") -replace \"\\?run=[^& ]*&?\", \"?\" }\n",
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
