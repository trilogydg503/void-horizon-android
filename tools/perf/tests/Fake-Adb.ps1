# Test double only. Never launches a process or accesses a device/filesystem profile.
$fixture = $global:VHPerfFixture
if (-not $fixture -or $args[0] -ne '-s' -or $args[1] -ne 'fixture-target') { throw 'Fake ADB requires its isolated fixture target' }
$command = $args[2..($args.Count - 1)] -join ' '
$global:LASTEXITCODE = 0
$fixture.Commands.Add($command)
function Fail-Native { $global:LASTEXITCODE = 1 }
function Hash-Fixture([string]$value) {
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($value)))).Replace('-', '').ToLowerInvariant() }
    finally { $sha.Dispose() }
}
switch -Regex ($command) {
    '^devices -l$' { 'List of devices attached'; 'fixture-target device model:Fixture'; break }
    '^shell dumpsys battery$' { 'USB powered: true'; break }
    '^shell dumpsys window$' {
        "mCurrentFocus=Window $($fixture.Focus)"
        "isKeyguardShowing=$($fixture.Locked.ToString().ToLowerInvariant())"
        break
    }
    '^shell dumpsys media_session$' { break }
    '^shell getprop ' { 'fixture'; break }
    '^shell dumpsys package ' { 'versionName=fixture'; break }
    '^shell am force-stop ' { break }
    '^shell run-as \S+ sh -c ''if test -e (\S+); then echo PRESENT; else echo ABSENT; fi''$' {
        $path = $Matches[1]
        if ($path -eq 'files/profile/session.json' -and -not $fixture.RemovalAttempted) {
            if ($fixture.Failure -eq 'probe-error') { Fail-Native; break }
            if ($fixture.Failure -eq 'probe-invalid') { 'invalid'; break }
        }
        if ($fixture.Files.ContainsKey($path)) { 'PRESENT' } else { 'ABSENT' }
        break
    }
    '^shell run-as \S+ sha256sum (\S+)$' {
        $path = $Matches[1]
        if ($fixture.Failure -eq 'original-hash-error' -and $path -eq 'files/profile/session.json' -and -not $fixture.RemovalAttempted) { Fail-Native; break }
        if ($fixture.Failure -eq 'backup-hash-invalid' -and $path -eq 'cache/vh-perf-session.json') { 'invalid hash'; break }
        if ($fixture.Failure -eq 'restore-hash-error' -and $path -eq 'files/profile/session.json' -and $fixture.RemovalAttempted) { Fail-Native; break }
        if (-not $fixture.Files.ContainsKey($path)) { Fail-Native; break }
        "$(Hash-Fixture $fixture.Files[$path])  $path"
        break
    }
    '^shell run-as \S+ cp (\S+) (\S+)$' {
        $source = $Matches[1]; $destination = $Matches[2]
        $fixture.Copies.Add("$source -> $destination")
        if (-not $fixture.Files.ContainsKey($source)) { Fail-Native; break }
        $fixture.Files[$destination] = $fixture.Files[$source]
        if ($destination -eq 'cache/vh-perf-session.json') {
            if ($fixture.Failure -eq 'backup-corrupt') { $fixture.Files[$destination] = 'CORRUPT' }
            if ($fixture.Failure -eq 'backup-copy-error') { $fixture.Files[$destination] = 'PARTIAL'; Fail-Native }
        } else {
            if ($fixture.Failure -in @('stage-copy-error', 'combined-failure')) { $fixture.Files[$destination] = 'PARTIAL'; Fail-Native }
            if ($fixture.Failure -eq 'stage-corrupt') { $fixture.Files[$destination] = 'CORRUPT' }
        }
        break
    }
    '^shell run-as \S+ touch (\S+)$' {
        if ($fixture.Failure -eq 'marker-error') { Fail-Native; break }
        $fixture.Files[$Matches[1]] = ''
        break
    }
    '^shell run-as \S+ rm (?:-f )?(\S+)$' {
        $path = $Matches[1]
        if ($path -eq 'files/profile/session.json') {
            if (-not $fixture.RemovalAttempted) {
                $fixture.RemovalAttempted = $true
                if ($fixture.Failure -eq 'remove-error') { Fail-Native; break }
                if ($fixture.Failure -eq 'remove-no-effect') { break }
                $fixture.Files.Remove($path)
                if ($fixture.Failure -eq 'remove-applied-error') { Fail-Native }
            } else {
                if ($fixture.Failure -eq 'absent-cleanup-error') { Fail-Native; break }
                $fixture.Files.Remove($path)
            }
        } else {
            if ($fixture.Failure -eq 'backup-delete-error' -and $path -eq 'cache/vh-perf-session.json') { Fail-Native; break }
            $fixture.Files.Remove($path)
        }
        break
    }
    '^shell run-as \S+ mv -f (\S+) (\S+)$' {
        $source = $Matches[1]; $destination = $Matches[2]
        if ($fixture.Failure -eq 'rename-error') { Fail-Native; break }
        $fixture.Files[$destination] = $fixture.Files[$source]
        $fixture.Files.Remove($source)
        break
    }
    '^shell date ' { '10-15 12:00:00.000'; break }
    '^shell am start -W ' {
        $fixture.Focus = 'com.voidhorizon.browser.debug/MainActivity'
        $fixture.Files['files/profile/session.json'] = 'MEASUREMENT SESSION'
        if ($fixture.Failure -eq 'backup-changed') { $fixture.Files['cache/vh-perf-session.json'] = 'CHANGED LATER' }
        if ($fixture.Failure -eq 'lock-during-run') { $fixture.Locked = $true }
        'TotalTime: 700'; 'LaunchState: COLD'
        break
    }
    '^logcat ' { 'Fully drawn com.voidhorizon.browser.debug/com.voidhorizon.browser.MainActivity: +1s700ms'; break }
    '^shell ps ' {
        if ($fixture.Failure -in @('measurement-error', 'combined-failure')) { Fail-Native; break }
        '100 com.voidhorizon.browser.debug'
        break
    }
    '^shell dumpsys meminfo ' { 'TOTAL PSS: 1000'; break }
    '^shell cat /proc/' { '100 (fixture) S 0 0 0 0 0 0 0 0 0 0 10 10'; break }
    '^shell input keyevent KEYCODE_HOME$' { $fixture.Focus = 'launcher'; break }
    default { throw "Unexpected fake ADB command: $command" }
}
