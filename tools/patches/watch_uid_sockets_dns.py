"""Patch: Watch-UidSockets.ps1 reports DNS to the phone's own resolvers separately.

On a fresh Gecko profile the app sent UDP/53 to the phone's configured DNS
server (Gecko network.dns.native_https_query looks up HTTPS records itself).
That is the same resolver every app uses, not a third-party host, so it is
listed as "system-dns" — still printed, never hidden — and does not fail the
check. DNS to any other server stays UNAPPROVED. Private DNS bypass is tracked
separately (GAP-GK-6).

Preflights every hunk; already-applied is a no-op; mixed or unknown state
aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\watch_uid_sockets_dns.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("tools") / "spike" / "Watch-UidSockets.ps1"

HUNKS = [
    (
        "if ($Launch) {\n",
        "# The phone's own configured DNS servers (addresses only; network names are never read).\n"
        "$resolvers = @{}\n"
        "foreach ($m in ((& $adb shell dumpsys connectivity) | Select-String -Pattern \"DnsAddresses: \\[([^\\]]*)\\]\" -AllMatches)) {\n"
        "    foreach ($g in $m.Matches) {\n"
        "        foreach ($a in ($g.Groups[1].Value -split \",\")) {\n"
        "            $ip = $a.Trim().TrimStart(\"/\")\n"
        "            if ($ip) { $resolvers[$ip] = $true }\n"
        "        }\n"
        "    }\n"
        "}\n"
        "\n"
        "if ($Launch) {\n",
    ),
    (
        "            $port = [Convert]::ToInt32($remote[1], 16)\n"
        "            $key = \"$f $addr`:$port\"\n",
        "            $port = [Convert]::ToInt32($remote[1], 16)\n"
        "            $key = \"$f $addr`:$port\"\n"
        "            if ($port -eq 53 -and $resolvers.ContainsKey($addr)) { $key = \"system-dns $key\" }\n",
    ),
    (
        "    if ($approved.ContainsKey($addr)) {\n",
        "    if ($k.StartsWith(\"system-dns \")) {\n"
        "        Write-Output (\"system-dns  {0,-40} the phone's configured resolver\" -f $k.Substring(11))\n"
        "    } elseif ($approved.ContainsKey($addr)) {\n",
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
        if text.count(new_n) == 1 and (old_n in new_n or text.count(old_n) == 0):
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
