<#
.SYNOPSIS
  Sends one adb input event to the phone ONLY if VOID HORIZON is the focused window.
  Prevents scripted taps/typing from landing in another app (2026-10-13 incident).

.EXAMPLE
  .\tools\fixtures\Send-AppInput.ps1 -Tap 538,240
  .\tools\fixtures\Send-AppInput.ps1 -Text "localhost:8711/history/page.html?run=r1"
  .\tools\fixtures\Send-AppInput.ps1 -Key 66

  Exit 0 = sent; exit 3 = refused because another window has focus (it is named).
#>
param(
    [int[]]$Tap,
    [string]$Text,
    [int]$Key = -1,
    [string]$Package = "com.voidhorizon.browser.debug"
)

$adb = "adb"
if (-not (Get-Command adb -ErrorAction SilentlyContinue)) {
    $adb = Join-Path $env:LOCALAPPDATA "Android\Sdk\platform-tools\adb.exe"
}
$serial = python (Join-Path $PSScriptRoot "..\device\phone.py") --package $Package
if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }

$focus = (& $adb -s $serial shell dumpsys window | Select-String "mCurrentFocus=" | Select-Object -First 1).Line
if ($focus -notmatch [regex]::Escape(" $Package/")) {
    $name = if ($focus -match ' u\d+ ([^/ }]+)') { $Matches[1] } else { "unknown" }
    Write-Output "REFUSED: focused window belongs to '$name', not $Package. No input sent."
    exit 3
}

if ($Tap) {
    & $adb -s $serial shell input tap $Tap[0] $Tap[1]
} elseif ($Text) {
    # adb input text: spaces must be %s and shell metacharacters escaped.
    $escaped = $Text.Replace(' ', '%s') -replace '([&;|<>()$`\\"''])', '\$1'
    & $adb -s $serial shell input text $escaped
} elseif ($Key -ge 0) {
    & $adb -s $serial shell input keyevent $Key
} else {
    Write-Output "Nothing to send: use -Tap x,y, -Text or -Key."
    exit 2
}
exit 0
