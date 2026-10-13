<#
.SYNOPSIS
  Refreshes the bundled uBlock Origin inputs (scriptlet resources + uBlock filters)
  from Ghostery's mirror at one pinned commit, and their provenance (SOURCES.json).

.DESCRIPTION
  Horizon Shield uses the Ghostery adblocker engine, which reads scriptlets in the
  resources.json format that Ghostery converts from uBlock Origin. Ghostery's
  runtime helper would download it from GitHub; the app never does that. This
  developer-time script downloads the files at a pinned commit of
  github.com/ghostery/adblocker (packages/adblocker/assets/ublock-origin/),
  size-bounded, into tools\shield\lists\ubo\, and writes lists\ubo\SOURCES.json.
  Keep -Commit at the release commit of the pinned @ghostery/adblocker version
  so the resources format matches the engine.

  Licence: uBlock Origin and uAssets are GPL-3.0 (owner-approved 2026-10-12).
  Only the YouTube subset of the filter files is compiled into the app
  (tools\shield\youtube-subset.mjs); the scriptlet resources ship in engine.bin.

  It does not rebuild or commit anything. Afterwards:
    1. review `git diff --stat tools\shield\lists\ubo`
    2. cd tools\shield; npm run build; npm test   (review lists\ubo\youtube-subset.txt)
    3. run the Shield suite and the YouTube check on the phone, then commit.

.EXAMPLE
  .\tools\shield\update-ubo.ps1
  .\tools\shield\update-ubo.ps1 -Commit <40-hex commit of ghostery/adblocker>
#>
param(
    [ValidatePattern('^[0-9a-f]{40}$')]
    [string]$Commit = "c18718adc33e82a086d996d0b0f75deb3d01745a",
    [string]$Release = "v2.20.1"
)
$ErrorActionPreference = "Stop"
$dir = Join-Path (Join-Path $PSScriptRoot "lists") "ubo"
New-Item -ItemType Directory -Force $dir | Out-Null
$sourcesPath = Join-Path $dir "SOURCES.json"
$maxBytes = 5MB
$base = "https://raw.githubusercontent.com/ghostery/adblocker/$Commit/packages/adblocker/assets/ublock-origin"
# filters.txt is read first; the yearly files are what its !#include lines name.
$files = @(
    "resources.json",
    "filters.txt",
    "filters-2020.txt", "filters-2021.txt", "filters-2022.txt", "filters-2023.txt",
    "filters-2024.txt", "filters-2025.txt", "filters-2026.txt",
    "quick-fixes.txt",
    "unbreak.txt"
)

$entries = @()
foreach ($f in $files) {
    $target = Join-Path $dir $f
    $tmp = "$target.download"
    curl.exe -sSL --fail --max-time 120 --max-filesize $maxBytes -o $tmp "$base/$f"
    if ($LASTEXITCODE -ne 0) { Remove-Item $tmp -ErrorAction SilentlyContinue; throw "download failed: $base/$f" }
    if ($f -eq "resources.json") {
        $doc = (Get-Content $tmp -Raw) | ConvertFrom-Json
        if (-not $doc.scriptlets -or -not $doc.redirects) { Remove-Item $tmp; throw "resources.json: missing scriptlets/redirects" }
        $title = "uBlock Origin scriptlets and redirect resources (Ghostery format)"
    } else {
        $titleLine = Get-Content $tmp -TotalCount 15 | Select-String "^! Title: (.+)$" | Select-Object -First 1
        if (-not $titleLine) { Remove-Item $tmp; throw "${f}: not an Adblock list header" }
        $title = $titleLine.Matches[0].Groups[1].Value
    }
    Move-Item -Force $tmp $target
    $sha = (Get-FileHash $target -Algorithm SHA256).Hash.ToLower()
    Write-Output ("{0,-18} sha256 {1}" -f $f, $sha)
    $entries += [ordered]@{ file = $f; title = $title; sha256 = $sha }
}

$out = [ordered]@{
    "_comment" = "uBlock Origin inputs for Horizon Shield, from Ghostery's mirror at a pinned commit. Refresh with tools/shield/update-ubo.ps1. Only the YouTube subset of the filter files is compiled into the app."
    source = "https://github.com/ghostery/adblocker/tree/$Commit/packages/adblocker/assets/ublock-origin"
    commit = $Commit
    release = $Release
    fetched = (Get-Date -Format "yyyy-MM-dd")
    upstream = "https://github.com/gorhill/uBlock (scriptlets) and https://github.com/uBlockOrigin/uAssets (filters)"
    license = "GPL-3.0 (uBlock Origin, uAssets); owner-approved 2026-10-12"
    attribution = "Raymond Hill and the uBlock Origin / uAssets contributors"
    files = $entries
}
$json = ($out | ConvertTo-Json -Depth 4) -replace "`r`n", "`n"
[System.IO.File]::WriteAllText($sourcesPath, $json + "`n", (New-Object System.Text.UTF8Encoding($false)))
Write-Output "wrote $sourcesPath"
