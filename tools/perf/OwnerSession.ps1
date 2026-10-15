# Session safety for Measure-Performance.ps1. Invoke-Device must check ADB's exit status.
# All paths are app-private, fixed project-owned paths; none comes from page content.
function Test-OwnerFile([string]$vhPath) {
    $vhProbe = ((Invoke-Device "run-as $Package sh -c 'if test -e $vhPath; then echo PRESENT; else echo ABSENT; fi'") -join "`n").Trim()
    if ($vhProbe -eq 'PRESENT') { return $true }
    if ($vhProbe -eq 'ABSENT') { return $false }
    throw 'Session file probe returned an invalid answer; no absence assumed'
}

function Get-OwnerHash([string]$vhPath) {
    $vhHashLine = ((Invoke-Device "run-as $Package sha256sum $vhPath") -join "`n").Trim()
    if ($vhHashLine -notmatch '^([0-9a-fA-F]{64})\s+') { throw 'Session hash is missing or invalid' }
    return $Matches[1].ToLowerInvariant()
}

function New-OwnerSessionState {
    return [pscustomobject]@{
        Original = 'files/profile/session.json'
        Backup = 'cache/vh-perf-session.json'
        Absent = 'cache/vh-perf-session.absent'
        Staged = 'files/profile/vh-perf-session.restore'
        Hash = $null
        Validated = $false
        WasAbsent = $false
        RemovalAttempted = $false
    }
}

function Assert-NoOwnerSessionBackup($vhState) {
    foreach ($vhPath in @($vhState.Backup, $vhState.Absent, $vhState.Staged)) {
        if (Test-OwnerFile $vhPath) { throw "Previous performance recovery file $vhPath exists; verify and recover it before another run" }
    }
}

function Save-OwnerSession($vhState) {
    if (Test-OwnerFile $vhState.Original) {
        $vhState.Hash = Get-OwnerHash $vhState.Original
        Invoke-Device "run-as $Package cp $($vhState.Original) $($vhState.Backup)" | Out-Null
        if ((Get-OwnerHash $vhState.Backup) -ne $vhState.Hash) {
            throw 'Session backup does not match; original untouched, backup retained for inspection'
        }
        $vhState.Validated = $true
    } else {
        Invoke-Device "run-as $Package touch $($vhState.Absent)" | Out-Null
        if (-not (Test-OwnerFile $vhState.Absent)) { throw 'Absent-session marker was not created; nothing removed' }
        $vhState.WasAbsent = $true
    }
    # A failed native command might have taken effect before its transport failed.
    # Recovery is needed from this point even if rm reports an error.
    $vhState.RemovalAttempted = $true
    Invoke-Device "run-as $Package rm -f $($vhState.Original)" | Out-Null
    if (Test-OwnerFile $vhState.Original) { throw 'Session was not set aside; measurement aborted' }
}

function Restore-OwnerSession($vhState) {
    # Crucial: a rejected/partial backup is never a restoration source.
    if (-not $vhState.RemovalAttempted) { return }
    if ($vhState.Validated) {
        if ((Get-OwnerHash $vhState.Backup) -ne $vhState.Hash) {
            throw 'Recovery backup changed; no restore attempted, recovery files retained'
        }
        # Stage beside the destination and verify before an atomic same-directory rename.
        Invoke-Device "run-as $Package cp $($vhState.Backup) $($vhState.Staged)" | Out-Null
        if ((Get-OwnerHash $vhState.Staged) -ne $vhState.Hash) {
            throw 'Staged restore does not match; original untouched, backup retained'
        }
        Invoke-Device "run-as $Package mv -f $($vhState.Staged) $($vhState.Original)" | Out-Null
        if ((Get-OwnerHash $vhState.Original) -ne $vhState.Hash) {
            throw 'Restored session does not match; backup retained'
        }
        Invoke-Device "run-as $Package rm $($vhState.Backup)" | Out-Null
        Write-Report 'Owner session.json restored (SHA-256 identical); app left stopped'
    } elseif ($vhState.WasAbsent) {
        if (-not (Test-OwnerFile $vhState.Absent)) { throw 'Absent-session recovery marker missing; no cleanup attempted' }
        Invoke-Device "run-as $Package rm -f $($vhState.Original)" | Out-Null
        if (Test-OwnerFile $vhState.Original) { throw 'Blank session cleanup failed; absent-session marker retained' }
        Invoke-Device "run-as $Package rm $($vhState.Absent)" | Out-Null
        Write-Report 'No session.json existed before; the run''s blank session was removed; app left stopped'
    } else {
        throw 'No validated session recovery state; recovery files retained'
    }
}
