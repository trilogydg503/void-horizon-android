"""BUG-031: Watch-UidSockets.ps1 sampled with four adb round trips per snapshot
(~1.5 s apart) and missed a short-lived HTTPS download (the in-app easylist.to
list update). Sample on the phone instead: one shell loop reads tcp/tcp6/udp/udp6
about every 0.1 s, filters this app's UID with awk and returns unique endpoints."""
from patch_support import apply

OLD = """$seen = @{}
$deadline = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $deadline) {
    foreach ($f in @("tcp", "tcp6", "udp", "udp6")) {
        foreach ($l in (& $adb shell "cat /proc/net/$f 2>/dev/null")) {
            $p = $l.Trim() -split "\\s+"
            if ($p.Count -lt 8 -or $p[7] -ne $uid) { continue }
            $remote = $p[2] -split ":"
            if ($remote[1] -eq "0000") { continue }
            $addr = if ($remote[0].Length -eq 8) { Convert-Ipv4Hex $remote[0] } else { Convert-Ipv6Hex $remote[0] }
            if ($addr -match "^127\\." -or $addr -eq "::1") { continue }
            $port = [Convert]::ToInt32($remote[1], 16)
            $key = "$f $addr`:$port"
            if ($port -eq 53 -and $resolvers.ContainsKey($addr)) { $key = "system-dns $key" }
            if (-not $seen.ContainsKey($key)) { $seen[$key] = $addr }
        }
    }
    Start-Sleep -Milliseconds 500
}
"""

NEW = """# BUG-031: sample on the phone (~0.1 s apart) rather than with four adb round trips
# per snapshot (~1.5 s apart), which missed short-lived connections. Columns of
# /proc/net/*: $3 = remote address, $8 = uid. Unconnected UDP (e.g. QUIC sendto) has
# no remote address and stays invisible to this check.
$remoteLoop = 'end=$(( $(date +%s) + SECONDS )); while [ $(date +%s) -lt $end ]; do for f in tcp tcp6 udp udp6; do awk -v f=$f -v u=UID ''$8==u {print f, $3}'' /proc/net/$f 2>/dev/null; done; sleep 0.1; done | sort -u'
$remoteLoop = $remoteLoop.Replace("SECONDS", "$Seconds").Replace("UID", "$uid")
$seen = @{}
foreach ($l in (& $adb shell $remoteLoop)) {
    $p = $l.Trim() -split "\\s+"
    if ($p.Count -lt 2) { continue }
    $f = $p[0]
    $remote = $p[1] -split ":"
    if ($remote.Count -lt 2 -or $remote[1] -eq "0000") { continue }
    $addr = if ($remote[0].Length -eq 8) { Convert-Ipv4Hex $remote[0] } else { Convert-Ipv6Hex $remote[0] }
    if ($addr -match "^127\\." -or $addr -eq "::1") { continue }
    $port = [Convert]::ToInt32($remote[1], 16)
    $key = "$f $addr`:$port"
    if ($port -eq 53 -and $resolvers.ContainsKey($addr)) { $key = "system-dns $key" }
    if (-not $seen.ContainsKey($key)) { $seen[$key] = $addr }
}
"""

apply([("tools/spike/Watch-UidSockets.ps1", [
    ("  Optionally (re)launches the package, then samples /proc/net/tcp, tcp6,\n"
     "  udp and udp6 on the phone for -Seconds, keeps sockets owned by the app's\n",
     "  Optionally (re)launches the package, then samples /proc/net/tcp, tcp6,\n"
     "  udp and udp6 on the phone (about every 0.1 s, on the phone itself) for\n"
     "  -Seconds, keeps sockets owned by the app's\n"),
    (OLD, NEW),
])])
