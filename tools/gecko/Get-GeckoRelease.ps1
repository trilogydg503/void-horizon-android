<#
.SYNOPSIS
  Gecko bump routine, step 1: compare the pinned GeckoView with the latest release.

.DESCRIPTION
  Reads the `geckoview` version from gradle\libs.versions.toml and the latest
  release from Mozilla's Maven metadata for the arm64 artifact. Exits 0 when
  up to date, 2 when a newer release exists, 1 on error. Read-only.

.EXAMPLE
  .\tools\gecko\Get-GeckoRelease.ps1
#>
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$catalog = Join-Path $repo "gradle\libs.versions.toml"

$pinnedLine = Select-String -Path $catalog -Pattern '^geckoview\s*=\s*"([^"]+)"' | Select-Object -First 1
if (-not $pinnedLine) { Write-Output "ERROR: no geckoview version in $catalog"; exit 1 }
$pinned = $pinnedLine.Matches[0].Groups[1].Value

$metaUrl = "https://maven.mozilla.org/maven2/org/mozilla/geckoview/geckoview-arm64-v8a/maven-metadata.xml"
$meta = (curl.exe -sSL --max-time 30 $metaUrl) -join ""
if ($meta -notmatch "<release>([^<]+)</release>") { Write-Output "ERROR: could not read $metaUrl"; exit 1 }
$latest = $Matches[1]

Write-Output "pinned : $pinned"
Write-Output "latest : $latest"
if ($pinned -eq $latest) {
    Write-Output "status : up to date"
    exit 0
}
Write-Output "status : UPDATE AVAILABLE - run the Gecko bump routine (CLAUDE.md)"
Write-Output "advisories: https://www.mozilla.org/security/advisories/"
exit 2
