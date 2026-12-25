<#
.SYNOPSIS
  Prints the total PSS (KB) of every process belonging to a package (main + Gecko child processes).

.DESCRIPTION
  Reads `dumpsys meminfo` "Total PSS by process" on the selected phone and sums
  the lines whose process name starts with the package. Prints only the package's
  own processes; other apps' lines are never printed. Phone: tools\device\phone.py.

.EXAMPLE
  .\tools\spike\Get-AppPss.ps1 -Package com.voidhorizon.browser.debug
#>
param([Parameter(Mandatory = $true)][string]$Package)
$ErrorActionPreference = "Stop"
$serial = python (Join-Path $PSScriptRoot "..\device\phone.py") --package $Package
if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
$lines = & $adb -s $serial shell dumpsys meminfo
$total = 0
$count = 0
$inPss = $false
foreach ($line in $lines) {
    # dumpsys lists processes in several sections (RSS and PSS); read only "Total PSS by process".
    if ($line -match '^Total PSS by process') { $inPss = $true; continue }
    if ($inPss -and $line -match '^Total ') { break }
    if ($inPss -and $line -match '^\s*([\d,]+)K:\s+(\S+)\s+\(pid\s+\d+') {
        $name = $Matches[2]
        # The package's own processes only (main and Gecko ":child" processes), not ".test" runners.
        if ($name -eq $Package -or $name.StartsWith("${Package}:")) {
            $total += [int]($Matches[1] -replace ',', '')
            $count++
        }
    }
}
Write-Output ("{0} processes, total PSS {1:N0} KB ({2:N0} MB)" -f $count, $total, ($total / 1024))
