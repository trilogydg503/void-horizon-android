<#
.SYNOPSIS
  Refreshes the bundled EasyList / EasyPrivacy / Fanboy's Annoyance (Strict only) files and
  their provenance (SOURCES.json).

.DESCRIPTION
  Downloads each list over HTTPS (size-bounded), prints old -> new version and
  SHA-256, and rewrites tools\shield\lists\SOURCES.json (UTF-8, no BOM).
  It does not rebuild or commit anything. Afterwards:
    1. review `git diff --stat tools\shield\lists`
    2. cd tools\shield; npm run build; npm test
    3. run the Shield suite on the phone (tools\spike\Invoke-AppCase.ps1) and
       Watch-UidSockets.ps1, then commit lists + generated assets together.
  Runtime list updates inside the app are a separate, later feature.

.PARAMETER Only
  Refresh only these files; every other entry in SOURCES.json is kept unchanged.

.EXAMPLE
  .\tools\shield\update-lists.ps1
.EXAMPLE
  .\tools\shield\update-lists.ps1 -Only fanboy-annoyance.txt
#>
param([string[]]$Only)
$ErrorActionPreference = "Stop"
$dir = Join-Path $PSScriptRoot "lists"
$sourcesPath = Join-Path $dir "SOURCES.json"
$maxBytes = 20MB
$lists = @(
    @{ file = "easylist.txt"; url = "https://easylist.to/easylist/easylist.txt" },
    @{ file = "easyprivacy.txt"; url = "https://easylist.to/easylist/easyprivacy.txt" },
    # Owner approval 2026-10-29: Strict mode only (docs/SHIELD-STRICT.md).
    @{ file = "fanboy-annoyance.txt"; url = "https://easylist.to/easylist/fanboy-annoyance.txt"; mode = "strict" },
    # Owner request 2026-12-01 (desktop BUG-143 parity): Balanced and Strict; uBO header format.
    @{ file = "ublock-filters.txt"; url = "https://ublockorigin.github.io/uAssets/filters/filters.min.txt"; format = "ublock" }
)

$old = @{}
if (Test-Path $sourcesPath) {
    foreach ($s in ((Get-Content $sourcesPath -Raw).TrimStart([char]0xFEFF) | ConvertFrom-Json).lists) { $old[$s.file] = $s }
}

$entries = @()
foreach ($l in $lists) {
    if ($Only -and $Only -notcontains $l.file) {
        if ($old[$l.file]) { $entries += $old[$l.file] }
        continue
    }
    $target = Join-Path $dir $l.file
    $tmp = "$target.download"
    curl.exe -sSL --fail --max-time 120 --max-filesize $maxBytes -o $tmp $l.url
    if ($LASTEXITCODE -ne 0) { Remove-Item $tmp -ErrorAction SilentlyContinue; throw "download failed: $($l.url)" }
    $head = Get-Content $tmp -TotalCount 30
    $titleLine = $head | Select-String "^! Title: (.+)$" | Select-Object -First 1
    if ($l.format -eq "ublock") {
        # uBlock filters: `! Title:` first, no `! Version:`; the version is `! Last modified:` in UTC.
        $modified = $head | Select-String "^! Last modified: (.+)$" | Select-Object -First 1
        if (-not $titleLine -or -not $modified -or ($head[0] -notmatch "^! Title: ")) { Remove-Item $tmp; throw "$($l.file): not a uBlock list header" }
        $when = $modified.Matches[0].Groups[1].Value.Trim()
        if ($when -notmatch "^(?:[A-Z][a-z]{2}, )?(\d{1,2} [A-Z][a-z]{2} \d{4} \d{2}:\d{2})(?::\d{2})? (?:\+0000|UTC|GMT)$") {
            Remove-Item $tmp; throw "$($l.file): Last modified is not a UTC time: $when"
        }
        $stamp = [datetime]::ParseExact($Matches[1], "d MMM yyyy HH:mm", [Globalization.CultureInfo]::InvariantCulture)
        $versionValue = $stamp.ToString("yyyyMMddHHmm")
    } else {
        $versionLine = $head | Select-String "^! Version: (.+)$" | Select-Object -First 1
        if (-not $titleLine -or -not $versionLine) { Remove-Item $tmp; throw "$($l.file): not an Adblock list header" }
        $versionValue = $versionLine.Matches[0].Groups[1].Value
    }
    Move-Item -Force $tmp $target
    $sha = (Get-FileHash $target -Algorithm SHA256).Hash.ToLower()
    $prev = $old[$l.file]
    $prevVersion = if ($prev) { $prev.version } else { "-" }
    Write-Output ("{0,-16} {1} -> {2}  sha256 {3}" -f $l.file, $prevVersion, $versionValue, $sha)
    $entry = [ordered]@{
        file = $l.file
        title = $titleLine.Matches[0].Groups[1].Value
        url = $l.url
        version = $versionValue
        sha256 = $sha
        fetched = (Get-Date -Format "yyyy-MM-dd")
        license = "Dual licensed GPL-3.0-or-later / CC BY-SA 3.0 or later (https://easylist.to/pages/licence.html)"
        attribution = "The EasyList authors (https://easylist.to/)"
    }
    if ($l.format -eq "ublock") {
        $entry.license = "GPL-3.0 (https://github.com/uBlockOrigin/uAssets/blob/master/LICENSE)"
        $entry.attribution = "Raymond Hill and the uBlock Origin / uAssets contributors"
        # uBO's own list: trusted scriptlets allowed; its YouTube rules come from the YouTube subset.
        $entry.format = "ublock"
        $entry.trusted = $true
        $entry.excludeYouTube = $true
    }
    if ($l.mode) { $entry.mode = $l.mode }
    $entries += $entry
}

$doc = [ordered]@{
    "_comment" = "Filter lists bundled into Horizon Shield. Refresh with tools/shield/update-lists.ps1, review the diff, rebuild (npm run build), retest."
    lists = $entries
}
$json = ($doc | ConvertTo-Json -Depth 4) -replace "`r`n", "`n"
[System.IO.File]::WriteAllText($sourcesPath, $json + "`n", (New-Object System.Text.UTF8Encoding($false)))
Write-Output "wrote $sourcesPath"
