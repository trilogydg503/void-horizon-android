<#
.SYNOPSIS
  Prints the total non-loopback network bytes Android has counted for one app.

.DESCRIPTION
  Sums every NetworkStatsHistory bucket in `dumpsys netstats detail` for the
  app's UID (Wi-Fi + mobile; loopback/adb-reverse fixture traffic is not
  counted). Run before and after a spike run and compare: any increase is
  traffic the engine sent to the outside world on its own.

  Output contains only the package, UID and byte counts — never network names.

.EXAMPLE
  .\tools\spike\Get-UidTraffic.ps1 -Package com.voidhorizon.spike.gecko
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern("^[A-Za-z0-9_.]+$")]
    [string]$Package
)

$ErrorActionPreference = "Stop"
$adb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $adb) { $adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
$serial = python (Join-Path $PSScriptRoot "..\device\phone.py") --package $Package
if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }

$uidLine = (& $adb -s $serial shell pm list packages -U $Package) | Where-Object { $_ -match "package:$([regex]::Escape($Package)) uid:(\d+)" }
if (-not $uidLine) { throw "Package $Package is not installed." }
$null = $uidLine -match "uid:(\d+)"
$uid = $Matches[1]

$rb = [long]0
$tb = [long]0
$grab = $false
foreach ($line in (& $adb -s $serial shell dumpsys netstats detail)) {
    if ($line -match "^\s+ident=.*\suid=(\d+)\s") {
        $grab = ($Matches[1] -eq $uid)
    } elseif ($grab -and $line -match "st=\d+ rb=(\d+) rp=\d+ tb=(\d+)") {
        $rb += [long]$Matches[1]
        $tb += [long]$Matches[2]
    }
}
[pscustomobject]@{ Package = $Package; Uid = $uid; ReceivedBytes = $rb; SentBytes = $tb }
