<#
.SYNOPSIS
  Fetches the current EasyList / EasyPrivacy into the YouTube canary's list cache.

.DESCRIPTION
  Downloads each list over HTTPS from easylist.to (the host Horizon Shield's in-app updater
  already uses; owner-approved 2026-10-14), size- and time-bounded, into
  test-results\youtube-canary\lists-cache (git-ignored), and writes cache.json with the
  fetch time, versions and SHA-256. Only a complete, header-checked set replaces the cache;
  a failed download keeps the previous cache. The offline Layer 1 check
  (tools\shield\youtube-regression.mjs, part of npm test) then checks these lists too.
  It never touches the bundled lists in tools\shield\lists or the app.

.EXAMPLE
  .\tools\canary\Update-ListCache.ps1
#>
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$cache = Join-Path $repo "test-results\youtube-canary\lists-cache"
$staging = "$cache.download"
$maxBytes = 20MB
$lists = @(
    @{ file = "easylist.txt"; title = "EasyList"; url = "https://easylist.to/easylist/easylist.txt" },
    @{ file = "easyprivacy.txt"; title = "EasyPrivacy"; url = "https://easylist.to/easylist/easyprivacy.txt" }
)

if (Test-Path $staging) { Remove-Item -Recurse -Force $staging }
New-Item -ItemType Directory -Force $staging | Out-Null
$entries = @()
try {
    foreach ($l in $lists) {
        $target = Join-Path $staging $l.file
        curl.exe -sSL --fail --proto "=https" --max-time 120 --max-filesize $maxBytes -o $target $l.url
        if ($LASTEXITCODE -ne 0) { throw "download failed: $($l.url)" }
        $head = Get-Content $target -TotalCount 30
        $title = ($head | Select-String "^! Title: (.+)$" | Select-Object -First 1)
        $version = ($head | Select-String "^! Version: (\d{12})$" | Select-Object -First 1)
        if (-not $title -or $title.Matches[0].Groups[1].Value.Trim() -ne $l.title -or -not $version) {
            throw "$($l.file): not the expected Adblock list header"
        }
        $entries += [ordered]@{
            file = $l.file; title = $l.title; url = $l.url
            version = $version.Matches[0].Groups[1].Value
            sha256 = (Get-FileHash $target -Algorithm SHA256).Hash.ToLower()
            bytes = (Get-Item $target).Length
        }
    }
} catch {
    Remove-Item -Recurse -Force $staging -ErrorAction SilentlyContinue
    Write-Output "list cache NOT updated: $($_.Exception.Message)"
    exit 1
}
$meta = [ordered]@{ fetched = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"); lists = $entries }
[System.IO.File]::WriteAllText((Join-Path $staging "cache.json"), ($meta | ConvertTo-Json -Depth 4), (New-Object System.Text.UTF8Encoding $false))
if (Test-Path $cache) { Remove-Item -Recurse -Force $cache }
Move-Item $staging $cache
foreach ($e in $entries) { Write-Output ("{0,-12} {1}  sha256 {2}" -f $e.title, $e.version, $e.sha256) }
Write-Output "list cache: $cache"
exit 0
