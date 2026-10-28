<#
.SYNOPSIS
  YouTube live canary (Layer 2): plays each approved video once, muted, in a throwaway
  canary profile on the phone and reports whether an ad was observed.

.DESCRIPTION
  On demand only (before a release, after filter-list updates, after each Gecko bump);
  never part of the default test run.

  Isolation: uses only the canary build type (package com.voidhorizon.browser.canary, its
  own data next to the owner's release and debug apps). Its data is cleared before and after
  each attempt (pm clear on that package only). The owner's apps are never stopped, cleared
  or installed over; their PIDs and install times are recorded before and after as proof.
  Not signed in to Google (fresh profile). Media is muted by the canary probe before it can
  play; the run refuses to start while another app plays media and stops if the canary ever
  takes audio focus. Each video plays once for about 60 s, with a pause between videos.

  Observed per video: the player's ad state and ad elements (canary probe), Shield's own
  BLOCK log (debuggable canary build only; host + path kept, queries dropped), ad requests
  the page loaded anyway, and whether the video position advanced.
  Verdicts: PASS / FAIL / INCONCLUSIVE (tools\canary\canary_report.py). On FAIL the lists are
  refreshed and the failed videos are rerun once; both results are kept.

  Output: test-results\youtube-canary\<date>.json (git-ignored) and one row appended to
  docs\YOUTUBE-CANARY.md. Screenshots stay in test-results (never commit them).

.PARAMETER Videos
  Video list (default tools\canary\youtube-videos.txt; owner-approved IDs only).

.PARAMETER Label
  "automated" (agent-run) or "manual" (the owner ran it). Owner confirmation of a run is
  recorded afterwards in docs\YOUTUBE-CANARY.md.

.PARAMETER SkipBuild
  Install the existing app\build\outputs\apk\canary\app-canary.apk without rebuilding.

.PARAMETER NoSummary
  Do not append a row to docs\YOUTUBE-CANARY.md (trial runs).

.EXAMPLE
  .\tools\canary\Invoke-YouTubeCanary.ps1
#>
param(
    [string]$Videos = (Join-Path $PSScriptRoot "youtube-videos.txt"),
    [ValidateSet("automated", "manual")][string]$Label = "automated",
    [switch]$SkipBuild,
    [switch]$NoSummary
)
$ErrorActionPreference = "Stop"
$Package = "com.voidhorizon.browser.canary"
$Activity = "$Package/com.voidhorizon.browser.MainActivity"
$Protected = @("com.voidhorizon.browser", "com.voidhorizon.browser.debug")
$VideoWaitSeconds = 95
$GapSeconds = 10
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$stamp = Get-Date -Format "yyyy-MM-dd_HHmm"
$outDir = Join-Path $repo "test-results\youtube-canary\$stamp"
New-Item -ItemType Directory -Force $outDir | Out-Null

$adbCommand = Get-Command adb -ErrorAction SilentlyContinue
$adb = if ($adbCommand) { $adbCommand.Source } else { Join-Path $env:LOCALAPPDATA "Android\Sdk\platform-tools\adb.exe" }
if (-not (Test-Path $adb)) { Write-Output "BLOCKED: adb not found"; exit 5 }

# --- Device check (AGENTS.md section 6): exactly one authorized device --------------------
$rows = & $adb devices -l | Select-Object -Skip 1 | Where-Object { $_.Trim() }
$ready = @($rows | Where-Object { ($_ -split "\s+")[1] -eq "device" })
if ($ready.Count -ne 1) {
    Write-Output "BLOCKED - HUMAN GATE: need exactly one authorized phone (found $($ready.Count); states: $(($rows | ForEach-Object { ($_ -split '\s+')[1] }) -join ', '))."
    Write-Output "Plug in and unlock the phone, accept USB debugging, then rerun."
    exit 5
}
$serial = ($ready[0] -split "\s+")[0]
function Adb { & $adb -s $serial @args }
function AdbText { (& $adb -s $serial @args) -join "`n" }

if ($Package -ne "com.voidhorizon.browser.canary") { throw "refusing: unexpected canary package $Package" }
function Clear-CanaryData {
    # The only data this script ever deletes: the canary package's own throwaway profile.
    if ($Package -ne "com.voidhorizon.browser.canary" -or $Protected -contains $Package) { throw "refusing to clear $Package" }
    Adb shell pm clear $Package | Out-Null
}

$device = [ordered]@{
    model = (AdbText shell getprop ro.product.model).Trim()
    android = (AdbText shell getprop ro.build.version.release).Trim()
    sdk = (AdbText shell getprop ro.build.version.sdk).Trim()
}
$battery = AdbText shell dumpsys battery
$device.usbPowered = $battery -match "USB powered: true"
if ($battery -match "level: (\d+)") { $device.battery = [int]$Matches[1] }
Write-Output "Device: $($device.model), Android $($device.android) (SDK $($device.sdk)), battery $($device.battery)%, USB powered $($device.usbPowered)"

$power = AdbText shell dumpsys power
$keyguard = AdbText shell dumpsys window
if ($power -notmatch "mWakefulness=Awake" -or $keyguard -match "mDreamingLockscreen=true" -or $keyguard -match "isKeyguardShowing=true") {
    Write-Output "BLOCKED - HUMAN GATE: the phone is asleep or locked. Unlock it and leave the screen on, then rerun."
    exit 5
}

# --- Audio is King guards ----------------------------------------------------------------
function Get-CanaryUid {
    $line = AdbText shell cmd package list packages -U $Package
    if ($line -match "uid:(\d+)") { return $Matches[1] }
    return $null
}
function Get-OtherMediaPlaying([string]$canaryUid) {
    # AudioPlaybackConfiguration records of other apps that are started and of media/game usage.
    $text = AdbText shell dumpsys audio
    $hits = @()
    foreach ($chunk in ($text -split "AudioPlaybackConfiguration piid:")) {
        if ($chunk -notmatch "state:started") { continue }
        if ($chunk -notmatch "usage=USAGE_(MEDIA|GAME|UNKNOWN)") { continue }
        if ($chunk -match "u/pid:(\d+)/") { $uid = $Matches[1] } else { $uid = "?" }
        if ($canaryUid -and $uid -eq $canaryUid) { continue }
        $hits += "uid $uid"
    }
    return $hits
}
function Get-PageViewBounds {
    # The engine view's place on the screen (the Compose holder around GeckoView), from a UI dump
    # of the canary window kept in /data/local/tmp and deleted right away. Null when not found.
    $remote = "/data/local/tmp/vh_canary_ui.xml"
    $local = Join-Path $outDir "ui.xml"
    Adb shell uiautomator dump $remote | Out-Null
    Adb pull $remote $local | Out-Null
    Adb shell unlink $remote | Out-Null
    if (-not (Test-Path $local)) { return $null }
    [xml]$ui = Get-Content $local -Raw
    Remove-Item $local
    $holder = $ui.SelectNodes("//node[@package='$Package' and @class='androidx.compose.ui.viewinterop.ViewFactoryHolder']") |
        Where-Object { $_.SelectSingleNode("node[@class='android.webkit.WebView']") } | Select-Object -First 1
    if (-not $holder -or $holder.bounds -notmatch "^\[(\d+),(\d+)\]\[(\d+),(\d+)\]$") { return $null }
    return @{ left = [int]$Matches[1]; top = [int]$Matches[2]; right = [int]$Matches[3]; bottom = [int]$Matches[4] }
}
function Test-CanaryInFront {
    # Input goes only to the canary app's own window, never to another app or the lock screen.
    $focus = (AdbText shell dumpsys window) -split "`n" | Where-Object { $_ -match "mCurrentFocus=" } | Select-Object -First 1
    return [bool]($focus -match [regex]::Escape("$Package/"))
}
function Test-CanaryHoldsFocus {
    $text = AdbText shell dumpsys audio
    return $text -match "pack: $([regex]::Escape($Package))\b"
}

# --- Owner apps: state before (never stopped, cleared or installed over) ------------------
function Get-AppState([string]$pkg) {
    $info = AdbText shell dumpsys package $pkg
    $state = [ordered]@{ package = $pkg; installed = $info -match "versionName=" }
    if ($info -match "lastUpdateTime=([^\r\n]+)") { $state.lastUpdateTime = $Matches[1].Trim() }
    $appPid = (AdbText shell pidof $pkg).Trim()
    $state.pid = if ($appPid) { $appPid } else { $null }
    return $state
}
$protectedBefore = @($Protected | ForEach-Object { Get-AppState $_ })

# --- Build and install the canary APK (its own package) -----------------------------------
$apk = Join-Path $repo "app\build\outputs\apk\canary\app-canary.apk"
if (-not $SkipBuild) {
    if (-not $env:JAVA_HOME) { $env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr" }
    Push-Location $repo
    try { & .\gradlew.bat :app:assembleCanary --console=plain | Select-Object -Last 3 } finally { Pop-Location }
    if ($LASTEXITCODE -ne 0) { Write-Output "FAILED: canary build"; exit 6 }
}
if (-not (Test-Path $apk)) { Write-Output "FAILED: no canary APK at $apk"; exit 6 }
$installOut = AdbText install -r $apk
if ($installOut -notmatch "Success") { Write-Output "FAILED: canary install: $installOut"; exit 6 }
$canaryUid = Get-CanaryUid

# --- Layer 1 on today's lists (PC-side cache, easylist.to) --------------------------------
$listCache = [ordered]@{ updated = $false }
& (Join-Path $PSScriptRoot "Update-ListCache.ps1") | ForEach-Object { Write-Output "  $_" }
$listCache.updated = ($LASTEXITCODE -eq 0)
$layer1Path = Join-Path $outDir "layer1.json"
Push-Location (Join-Path $repo "tools\shield")
try { node youtube-regression.mjs --json $layer1Path | ForEach-Object { Write-Output "  $_" } } finally { Pop-Location }
$layer1Exit = $LASTEXITCODE
$cacheMeta = Join-Path $repo "test-results\youtube-canary\lists-cache\cache.json"
if (Test-Path $cacheMeta) { $listCache.cache = Get-Content $cacheMeta -Raw | ConvertFrom-Json }

$ids = @(Get-Content $Videos | ForEach-Object { ($_ -replace "#.*$", "").Trim() } | Where-Object { $_ })
foreach ($id in $ids) { if ($id -notmatch "^[A-Za-z0-9_-]{11}$") { throw "invalid video id in ${Videos}: $id" } }
if ($ids.Count -lt 1) { throw "no videos in $Videos" }

function Get-DeviceTime { [double]((AdbText shell date +%s).Trim()) }
$script:logLines = New-Object System.Collections.Generic.List[string]
$script:logSeen = New-Object System.Collections.Generic.HashSet[string]
function Update-Log([string]$appPid) {
    # Bounded, PID-scoped dump of the two canary tags; merged so a wrapped ring buffer loses nothing seen before.
    foreach ($line in (& $adb -s $serial logcat -d "--pid=$appPid" -v epoch -s "VHCanary:I" "VHEngine:I")) {
        if ($script:logSeen.Add($line)) { $script:logLines.Add($line) }
    }
}
function Wait-Log([string]$appPid, [string]$pattern, [int]$seconds) {
    $deadline = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $deadline) {
        Update-Log $appPid
        if ($script:logLines | Where-Object { $_ -match $pattern }) { return $true }
        Start-Sleep -Seconds 2
    }
    return $false
}

# Returns only the attempt object: progress goes to Write-Host, never into the output stream.
function Invoke-Attempt([string]$attemptLabel, [string[]]$videoIds) {
    $script:logLines.Clear(); $script:logSeen.Clear()
    $safety = New-Object System.Collections.Generic.List[string]
    $results = @()
    $logPath = Join-Path $outDir (($attemptLabel -replace "\W", "-") + ".log")
    $others = Get-OtherMediaPlaying $canaryUid
    if ($others.Count -gt 0) {
        Write-Host "REFUSED: another app is playing media ($($others -join ', ')). The canary never runs over your audio."
        return @{ label = $attemptLabel; log = $logPath; videos = @(); safety = @("refused: other media playing"); refused = $true }
    }
    Clear-CanaryData
    try {
        Adb shell am start -W -n $Activity | Out-Null
        $appPid = ""
        for ($i = 0; $i -lt 20 -and -not $appPid; $i++) { Start-Sleep -Milliseconds 500; $appPid = (AdbText shell pidof $Package).Trim() }
        if (-not $appPid) { throw "canary app did not start" }
        if (-not (Wait-Log $appPid "VHCanary\s*: PROBE_READY" 60)) { $safety.Add("probe not ready within 60 s") }
        if (-not (Wait-Log $appPid "Shield active" 60)) { $safety.Add("Shield not active within 60 s") }
        # Fresh profile = bundled lists; the in-app updater fetches current ones (easylist.to) when due.
        [void](Wait-Log $appPid "List update outcome=" 120)
        foreach ($id in $videoIds) {
            $others = Get-OtherMediaPlaying $canaryUid
            if ($others.Count -gt 0) { $safety.Add("stopped before ${id}: other media started playing ($($others -join ', '))"); break }
            $start = Get-DeviceTime
            Write-Host "  $id ..."
            Adb shell am start -a android.intent.action.VIEW -c android.intent.category.BROWSABLE -d "https://m.youtube.com/watch?v=$id" $Package | Out-Null
            $shot = $null
            $taps = 0
            $page = $null
            $deadline = (Get-Date).AddSeconds($VideoWaitSeconds)
            $doneSeen = $false
            while ((Get-Date) -lt $deadline -and -not $doneSeen) {
                Start-Sleep -Seconds 5
                if (Test-CanaryHoldsFocus) { $safety.Add("${id}: canary app took audio focus"); break }
                if (-not $shot -and ((Get-DeviceTime) - $start) -ge 25) {
                    $remote = "/data/local/tmp/vh_canary_shot.png"
                    Adb shell screencap -p $remote | Out-Null
                    $shotName = ("$attemptLabel-$id.png" -replace "\s", "-")
                    $shot = Join-Path $outDir $shotName
                    Adb pull $remote $shot | Out-Null
                    Adb shell rm $remote | Out-Null
                }
                Update-Log $appPid
                $doneSeen = [bool]($script:logLines | Where-Object { $_ -match '"phase":"done"' -and $_ -match ('"v":"' + [regex]::Escape($id) + '"') })
                # VOID HORIZON starts media only on a user gesture. While the probe reports the player
                # waiting, tap its own play button (at most twice), only with the canary app in front.
                # The page's play() is then muted by the probe's mute guard.
                if (-not $doneSeen -and $taps -lt 2) {
                    $latest = $script:logLines | Where-Object { $_ -match '"phase":"sample"' -and $_ -match ('"v":"' + [regex]::Escape($id) + '"') } | Select-Object -Last 1
                    if ($latest -match '"tap":\[(\d+),(\d+)\]') {
                        $tx = [int]$Matches[1]; $ty = [int]$Matches[2]
                        if (-not (Test-CanaryInFront)) { $safety.Add("${id}: tap skipped, canary app not in front") }
                        else {
                            if (-not $page) { $page = Get-PageViewBounds }
                            $x = if ($page) { $page.left + $tx } else { -1 }
                            $y = if ($page) { $page.top + $ty } else { -1 }
                            if ($page -and $x -lt $page.right -and $y -lt $page.bottom) { Adb shell input tap $x $y | Out-Null; $taps++ }
                            else { $safety.Add("${id}: tap skipped, play button outside the page view"); $taps = 2 }
                        }
                    }
                }
            }
            $end = Get-DeviceTime
            $results += [ordered]@{ id = $id; start = $start - 1; end = $end + 1; screenshot = $shot; taps = $taps }
            if ($safety | Where-Object { $_ -match "audio focus" }) { break }
            Start-Sleep -Seconds $GapSeconds
        }
        Update-Log $appPid
    } finally {
        Adb shell am force-stop $Package | Out-Null
        Clear-CanaryData
        [System.IO.File]::WriteAllLines($logPath, $script:logLines, (New-Object System.Text.UTF8Encoding $false))
    }
    return @{ label = $attemptLabel; log = $logPath; videos = $results; safety = @($safety) }
}

function Write-Meta([object[]]$attempts, [string]$path) {
    $engine = (Select-String -Path (Join-Path $repo "gradle\libs.versions.toml") -Pattern '^geckoview\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
    Push-Location $repo
    try {
        $commit = (git rev-parse --short HEAD).Trim()
        if (git status --porcelain) { $commit += "+dirty" }
    } finally { Pop-Location }
    $protectedAfter = @($Protected | ForEach-Object { Get-AppState $_ })
    $iso = [ordered]@{
        canaryPackage = $Package; profileClearedBeforeAndAfter = $true; signedIn = $false
        ownerAppsBefore = $protectedBefore; ownerAppsAfter = $protectedAfter
        ownerAppsUnchanged = (($protectedBefore | ConvertTo-Json -Compress) -eq ($protectedAfter | ConvertTo-Json -Compress))
    }
    $meta = [ordered]@{
        date = (Get-Date -Format "yyyy-MM-dd HH:mm"); build = $commit; engine = "GeckoView $engine"; label = $Label
        device = $device; isolation = $iso; listCache = $listCache
        layer1 = [ordered]@{ exit = $layer1Exit; result = $layer1Path }
        attempts = $attempts
    }
    [System.IO.File]::WriteAllText($path, ($meta | ConvertTo-Json -Depth 10), (New-Object System.Text.UTF8Encoding $false))
}

$report = Join-Path $repo "tools\canary\canary_report.py"
$result = Join-Path $repo "test-results\youtube-canary\$stamp.json"
$metaPath = Join-Path $outDir "run.json"
$attempts = @(Invoke-Attempt "run 1" $ids)
Write-Meta $attempts $metaPath
python $report --meta $metaPath --out $result | Out-Null
$first = Get-Content $result -Raw | ConvertFrom-Json
if ($first.overall -eq "FAIL") {
    $failed = @($first.attempts[0].videos | Where-Object { $_.verdict -eq "FAIL" } | ForEach-Object { $_.video })
    Write-Output "FAIL observed for $($failed -join ', '): refreshing lists and rerunning those once."
    & (Join-Path $PSScriptRoot "Update-ListCache.ps1") | ForEach-Object { Write-Output "  $_" }
    Start-Sleep -Seconds 30
    $attempts += Invoke-Attempt "rerun" $failed
    Write-Meta $attempts $metaPath
}
$summaryArgs = @()
if (-not $NoSummary) { $summaryArgs = @("--summary", (Join-Path $repo "docs\YOUTUBE-CANARY.md")) }
python $report --meta $metaPath --out $result @summaryArgs
$code = $LASTEXITCODE
$final = Get-Content $result -Raw | ConvertFrom-Json
if (-not $final.isolation.ownerAppsUnchanged) {
    Write-Output "WARNING: an owner app's state changed during the run (see isolation in $result). It was not touched by this script; check before trusting the run."
}
Write-Output "Result: $result"
exit $code
