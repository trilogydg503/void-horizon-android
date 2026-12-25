<#
.SYNOPSIS
  Prints VOID HORIZON's own media session from `dumpsys media_session` (actions,
  custom actions, position, extras). Other apps' sessions are never printed.

.EXAMPLE
  .\tools\fixtures\Show-MediaSession.ps1
  .\tools\fixtures\Show-MediaSession.ps1 -Package com.voidhorizon.browser
#>
param(
    [string]$Package = "com.voidhorizon.browser.debug"
)

$adb = "adb"
if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
    $adb = Join-Path $env:LOCALAPPDATA "Android\Sdk\platform-tools\adb.exe"
}
$serial = python (Join-Path $PSScriptRoot "..\device\phone.py") --package $Package
if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }

$lines = & $adb -s $serial shell dumpsys media_session
$inside = $false
$found = $false
foreach ($line in $lines) {
    # Each session record starts with "<tag> <package>/<tag> (userId=...)"; a record ends at the next one.
    if ($line -match '^\s{4}\S.*\(userId=') {
        $inside = $line -match [regex]::Escape(" $Package/")
    } elseif ($line -match '^\s{0,3}\S') {
        # A less-indented line starts the next global section (it can name other apps).
        $inside = $false
    }
    if ($inside) {
        $found = $true
        $line
    }
}
if (-not $found) { "no media session for $Package" }
