<#
.SYNOPSIS
  Runs one engine-spike fixture case on the phone and reports what reached the fixture servers.

.DESCRIPTION
  Prerequisites (repo root, PowerShell):
    python tools\fixtures\shield_fixture_server.py      # in another window
    adb reverse tcp:8711 tcp:8711
    adb reverse tcp:8712 tcp:8712
    spike APK installed (adb install -r ...)

  The script force-stops only the spike package, starts the case with a unique
  run id, waits, saves the spike's PID-scoped VHSpike log to logs\spike\<run>.txt
  and lists every request the fixture servers logged for that run.
  A request under /ads/ or /track/ in the server log is a LEAK: the engine let
  a blocked request reach the network.

.EXAMPLE
  .\tools\spike\Invoke-SpikeCase.ps1 -Case cold -Run wv-cold-1 -Fresh
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("index", "cold", "popup", "popup-auto", "redirect", "redirect-nav", "ws", "media", "sw", "engine")]
    [string]$Case,

    [Parameter(Mandatory = $true)]
    [ValidatePattern("^[A-Za-z0-9_-]{1,40}$")]
    [string]$Run,

    [string]$Package = "com.voidhorizon.spike.webview",
    [string]$Activity = ".SpikeActivity",
    [bool]$SwClient = $true,
    [switch]$Fresh,
    [ValidateSet("", "ready", "installed", "none")]
    [string]$Gate = "",
    [switch]$Private,
    [int]$WaitSeconds = 8
)

$ErrorActionPreference = "Stop"
$adb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $adb) { $adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
$serial = python (Join-Path $PSScriptRoot "..\device\phone.py") --package $Package
if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }

$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$requestLog = Join-Path $repo "logs\fixtures\requests.jsonl"
$spikeLogDir = Join-Path $repo "logs\spike"
New-Item -ItemType Directory -Force $spikeLogDir | Out-Null

& $adb -s $serial shell am force-stop $Package
$startArgs = @("shell", "am", "start", "-W", "-n", "$Package/$Activity",
    "--es", "case", $Case, "--es", "run", $Run,
    "--ez", "sw_client", $SwClient.ToString().ToLower(),
    "--ez", "fresh", $Fresh.IsPresent.ToString().ToLower())
if ($Gate) { $startArgs += @("--es", "gate", $Gate) }
if ($Private) { $startArgs += @("--ez", "private", "true") }
& $adb -s $serial @startArgs | Out-Null
Start-Sleep -Seconds $WaitSeconds

$appPid = (& $adb -s $serial shell pidof $Package)
$logFile = Join-Path $spikeLogDir "$Run.txt"
if ($appPid) {
    & $adb -s $serial logcat -d --pid=$appPid -t 4000 -s VHSpike | Set-Content -Encoding utf8 $logFile
} else {
    Set-Content -Encoding utf8 $logFile "no process for $Package"
}

Write-Output "case=$Case run=$Run package=$Package gate=$Gate private=$($Private.IsPresent) sw_client=$SwClient fresh=$($Fresh.IsPresent) pid=$appPid"
Write-Output "--- engine decisions (logs\spike\$Run.txt)"
Get-Content $logFile | Where-Object { $_ -match "INTERCEPT|NAV |POPUP|RENDERER_GONE|REJECT" } |
    ForEach-Object { ($_ -replace "^.*VHSpike\s*:\s*", "") -replace "\?run=[^& ]*&?", "?" }
Get-Content $logFile | Where-Object { $_ -match "SHIELD_|LOAD |READY_TIMEOUT|ENGINE" } |
    ForEach-Object { ($_ -replace "^.*VHSpike\s*:\s*", "") -replace "\?run=[^& ]*&?", "?" }

Write-Output "--- reached fixture servers"
$leaks = 0
$hits = @()
if (Test-Path $requestLog) {
    $hits = Get-Content $requestLog | ForEach-Object { $_ | ConvertFrom-Json } |
        Where-Object { $_.path -match "run=$Run(&|$)" }
}
foreach ($h in $hits) {
    $verdict = "ok"
    if ($h.server -eq "third" -and $h.path -match "^/(ads|track)/") { $verdict = "LEAK"; $leaks++ }
    $caseTag = if ($h.path -match "case=([^&]+)") { $Matches[1] } else { "-" }
    Write-Output ("{0,-4} {1,-5} {2} {3} case={4} dest={5} sw={6}" -f $verdict, $h.server, $h.status, ($h.path -replace "\?.*$", ""), $caseTag, $h.sec_fetch_dest, $h.service_worker)
}
Write-Output "--- summary: $($hits.Count) request(s) reached servers, $leaks LEAK(s)"
