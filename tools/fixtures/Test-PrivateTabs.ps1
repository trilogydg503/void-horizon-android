<#
.SYNOPSIS
    Proves private tabs and storage are absent after targeted background process death.
.DESCRIPTION
    Requires installed debug/test APKs, unlocked USB phone and fixtures on 8711/8712.
    OwnerSessionGuard restores the original saved normal tabs after each completed phase.
    Never clears profiles, uninstalls, or changes phone settings.
#>
$ErrorActionPreference = 'Stop'
$vhAdb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $vhAdb) { $vhAdb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
if (-not (Test-Path -LiteralPath $vhAdb)) { throw 'ADB not found' }
if (-not $env:ANDROID_SERIAL) { throw 'Set ANDROID_SERIAL to the selected USB phone' }
$vhPackage = 'com.voidhorizon.browser.debug'
$vhRunner = "$vhPackage.test/com.voidhorizon.browser.ProfileSafeRunner"

function Assert-Device {
    $vhRows = @(& $vhAdb devices -l)
    if (-not ($vhRows | Where-Object { ($_ -split '\s+')[0] -eq $env:ANDROID_SERIAL -and ($_ -split '\s+')[1] -eq 'device' })) {
        throw 'Selected phone unavailable'
    }
    if (-not ((& $vhAdb -s $env:ANDROID_SERIAL shell dumpsys battery) -match 'USB powered: true')) { throw 'USB connection required' }
    Write-Output 'Selected USB phone ready'
}

function Assert-Focus {
    $vhFocus = & $vhAdb -s $env:ANDROID_SERIAL shell dumpsys window
    if (-not ($vhFocus -match "mCurrentFocus=.*$vhPackage/")) { throw 'Browser not focused; input refused' }
}

function Tap-Node([string]$vhAttribute, [string]$vhPattern) {
    Assert-Focus
    & $vhAdb -s $env:ANDROID_SERIAL shell uiautomator dump /data/local/tmp/vh_private_ui.xml | Out-Null
    & $vhAdb -s $env:ANDROID_SERIAL pull /data/local/tmp/vh_private_ui.xml logs\private-ui.xml | Out-Null
    & $vhAdb -s $env:ANDROID_SERIAL shell rm /data/local/tmp/vh_private_ui.xml
    [xml]$vhXml = Get-Content -Raw -Encoding utf8 logs\private-ui.xml
    $vhNode = @($vhXml.SelectNodes('//node') | Where-Object { $_.GetAttribute($vhAttribute) -match $vhPattern })
    if ($vhNode.Count -ne 1) { throw "Expected one browser UI node: $vhPattern" }
    if ($vhNode[0].bounds -notmatch '^\[(\d+),(\d+)\]\[(\d+),(\d+)\]$') { throw 'Bad UI bounds' }
    $vhX = [int](([int]$Matches[1] + [int]$Matches[3]) / 2)
    $vhY = [int](([int]$Matches[2] + [int]$Matches[4]) / 2)
    Assert-Focus
    & $vhAdb -s $env:ANDROID_SERIAL shell input tap $vhX $vhY
}

function Invoke-Verify([string]$vhKey) {
    Assert-Device
    $vhOutput = @(& $vhAdb -s $env:ANDROID_SERIAL shell am instrument -w -r -e class com.voidhorizon.browser.PrivateTabsTest#verifyPrivateProcessDeath -e vhPrivateDeath verify -e vhPrivateKey $vhKey -e listener com.voidhorizon.browser.FixtureHistoryCleanup $vhRunner)
    $vhOutput | Set-Content -Encoding utf8 logs\private-death-verify.txt
    if ($LASTEXITCODE -ne 0 -or -not ($vhOutput -match 'OK \(1 test\)')) { throw 'Private death verification failed' }
    Write-Output 'PASS restart: no private tabs/media; private cookies/storage empty'
}

Get-Date -Format o | Set-Content -Encoding utf8 logs\private-death-start.txt
Assert-Device
& $vhAdb -s $env:ANDROID_SERIAL shell am start -W -n "$vhPackage/com.voidhorizon.browser.MainActivity" | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Launch failed' }
Start-Sleep -Seconds 2
Tap-Node 'content-desc' '^Open tabs: \d+$'
Tap-Node 'text' '^New private tab$'
Tap-Node 'content-desc' '^Address'
$vhKey = 'death' + [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
$vhAddress = "localhost:8711/private/storage.html?run=privdeath&key=$vhKey&set=secret"
$vhEscaped = $vhAddress -replace '([&;|<>()$`\\"''])', '\$1'
Assert-Focus
& $vhAdb -s $env:ANDROID_SERIAL shell input text $vhEscaped
Assert-Focus
& $vhAdb -s $env:ANDROID_SERIAL shell input keyevent 66
$vhReady = $false
for ($vhTry = 0; $vhTry -lt 20; $vhTry++) {
    Start-Sleep -Seconds 1
    $vhReady = @(Get-Content -Encoding utf8 logs\fixtures\requests.jsonl | Select-Object -Last 100 | ForEach-Object { ConvertFrom-Json $_ } | Where-Object { $_.path -match "run=privdeath&key=vh-private-$vhKey&state=cookie%3Dempty%20storage%3Dempty%20now%3Dsecret%2Fsecret" }).Count -eq 1
    if ($vhReady) { break }
}
if (-not $vhReady) { throw 'Private storage fixture did not report ready' }
Start-Sleep -Seconds 1
$vhSaved = & $vhAdb -s $env:ANDROID_SERIAL shell run-as $vhPackage cat files/profile/session.json
if ($vhSaved -match $vhKey) { throw 'Private URL reached saved session' }
Write-Output 'PASS live private tab: cookie/storage set; private URL absent from saved session'
Assert-Focus
& $vhAdb -s $env:ANDROID_SERIAL shell input keyevent KEYCODE_HOME
Start-Sleep -Seconds 2
$vhBefore = & $vhAdb -s $env:ANDROID_SERIAL shell pidof $vhPackage
if (-not $vhBefore) { throw 'No main process before kill' }
Assert-Device
& $vhAdb -s $env:ANDROID_SERIAL shell am kill $vhPackage
if ($LASTEXITCODE -ne 0) { throw 'Targeted kill failed' }
Start-Sleep -Seconds 2
if (& $vhAdb -s $env:ANDROID_SERIAL shell pidof $vhPackage) { throw 'Main process survived; death not established' }
Write-Output 'PASS am kill: main process exited'
Invoke-Verify $vhKey
python tools\fixtures\verify_private_tabs.py --since-file logs\private-death-start.txt --death
if ($LASTEXITCODE -ne 0) { throw 'Private death server audit failed' }
