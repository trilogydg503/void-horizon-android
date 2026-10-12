<#
.SYNOPSIS
  Lists every remote endpoint an app's UID connects to, and matches it against the approved hosts.

.DESCRIPTION
  Engine self-traffic check that does not depend on Gecko's own logging.
  Optionally (re)launches the package, then samples /proc/net/tcp, tcp6,
  udp and udp6 on the phone for -Seconds, keeps sockets owned by the app's
  UID, decodes their remote address:port, and compares each address with the
  current DNS answers for the approved hosts (resolved on this PC — run it on
  the same network as the phone; CDNs can answer differently elsewhere).

  Loopback (adb reverse fixtures) and unconnected sockets are ignored.
  Output contains only addresses, ports and host names — never network names.
  An UNAPPROVED line means traffic to an address none of the approved hosts
  resolve to: investigate before shipping.

.EXAMPLE
  .\tools\spike\Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 60
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern("^[A-Za-z0-9_.]+$")]
    [string]$Package,
    [int]$Seconds = 60,
    [switch]$Launch,
    [string[]]$ApprovedHosts = @(
        "firefox.settings.services.mozilla.com",
        "firefox-settings-attachments.cdn.mozilla.net",
        "content-signature-2.cdn.mozilla.net"
    )
)

$ErrorActionPreference = "Stop"
$adb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $adb) { $adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
if (-not $env:ANDROID_SERIAL) { throw "Set `$env:ANDROID_SERIAL to the target phone first." }

$uidLine = (& $adb shell pm list packages -U $Package) | Where-Object { $_ -match "package:$([regex]::Escape($Package)) uid:(\d+)" }
if (-not $uidLine) { throw "Package $Package is not installed." }
$null = $uidLine -match "uid:(\d+)"
$uid = $Matches[1]

function Convert-Ipv4Hex([string]$h) {
    $b = for ($i = 6; $i -ge 0; $i -= 2) { [Convert]::ToInt32($h.Substring($i, 2), 16) }
    return ($b -join ".")
}

function Convert-Ipv6Hex([string]$h) {
    # 4 little-endian 32-bit words.
    $bytes = New-Object byte[] 16
    for ($w = 0; $w -lt 4; $w++) {
        for ($k = 0; $k -lt 4; $k++) {
            $bytes[$w * 4 + $k] = [Convert]::ToByte($h.Substring($w * 8 + (3 - $k) * 2, 2), 16)
        }
    }
    $ip = New-Object System.Net.IPAddress (, $bytes)
    if ($ip.IsIPv4MappedToIPv6) { return $ip.MapToIPv4().ToString() }
    return $ip.ToString()
}

$approved = @{}
foreach ($h in $ApprovedHosts) {
    foreach ($r in (Resolve-DnsName $h -ErrorAction SilentlyContinue | Where-Object { $_.Type -in @("A", "AAAA") })) {
        $approved[$r.IPAddress] = $h
    }
}

# The phone's own configured DNS servers (addresses only; network names are never read).
$resolvers = @{}
foreach ($m in ((& $adb shell dumpsys connectivity) | Select-String -Pattern "DnsAddresses: \[([^\]]*)\]" -AllMatches)) {
    foreach ($g in $m.Matches) {
        foreach ($a in ($g.Groups[1].Value -split ",")) {
            $ip = $a.Trim().TrimStart("/")
            if ($ip) { $resolvers[$ip] = $true }
        }
    }
}

if ($Launch) {
    # monkey reports to stderr; Windows PowerShell 5.1 would turn that into a terminating error under Stop.
    $ErrorActionPreference = "Continue"
    & $adb shell am force-stop $Package
    & $adb shell monkey -p $Package -c android.intent.category.LAUNCHER 1 2>&1 | Out-Null
    $ErrorActionPreference = "Stop"
}

$seen = @{}
$deadline = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $deadline) {
    foreach ($f in @("tcp", "tcp6", "udp", "udp6")) {
        foreach ($l in (& $adb shell "cat /proc/net/$f 2>/dev/null")) {
            $p = $l.Trim() -split "\s+"
            if ($p.Count -lt 8 -or $p[7] -ne $uid) { continue }
            $remote = $p[2] -split ":"
            if ($remote[1] -eq "0000") { continue }
            $addr = if ($remote[0].Length -eq 8) { Convert-Ipv4Hex $remote[0] } else { Convert-Ipv6Hex $remote[0] }
            if ($addr -match "^127\." -or $addr -eq "::1") { continue }
            $port = [Convert]::ToInt32($remote[1], 16)
            $key = "$f $addr`:$port"
            if ($port -eq 53 -and $resolvers.ContainsKey($addr)) { $key = "system-dns $key" }
            if (-not $seen.ContainsKey($key)) { $seen[$key] = $addr }
        }
    }
    Start-Sleep -Milliseconds 500
}

Write-Output "package $Package (uid $uid), sampled $Seconds s"
$unapproved = 0
foreach ($k in ($seen.Keys | Sort-Object)) {
    $addr = $seen[$k]
    if ($k.StartsWith("system-dns ")) {
        Write-Output ("system-dns  {0,-40} the phone's configured resolver" -f $k.Substring(11))
    } elseif ($approved.ContainsKey($addr)) {
        Write-Output ("approved    {0,-40} {1}" -f $k, $approved[$addr])
    } else {
        $unapproved++
        $ptr = (Resolve-DnsName $addr -Type PTR -ErrorAction SilentlyContinue | Select-Object -First 1).NameHost
        Write-Output ("UNAPPROVED  {0,-40} ptr={1}" -f $k, $ptr)
    }
}
Write-Output "summary: $($seen.Count) remote endpoint(s), $unapproved unapproved"
if ($unapproved -gt 0) { exit 3 }
