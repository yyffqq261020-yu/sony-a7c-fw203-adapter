param([string]$Source = '', [ValidateSet('', 'v0.4.0', 'v0.5.0')][string]$Version = '')
$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
Set-Location -LiteralPath $taskRoot
$pythonExe = $null
$prefixArgs = @()
foreach ($candidate in @((Join-Path $taskRoot '.venv/Scripts/python.exe'), (Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'))) {
    if (Test-Path -LiteralPath $candidate) { $pythonExe = $candidate; break }
}
if (-not $pythonExe) {
    foreach ($name in @('py', 'python')) {
        $command = Get-Command $name -ErrorAction SilentlyContinue
        if ($command) {
            $testArgs = if ($name -eq 'py') { @('-3', '--version') } else { @('--version') }
            & $command.Source @testArgs 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) {
                $pythonExe = $command.Source
                if ($name -eq 'py') { $prefixArgs = @('-3') }
                break
            }
        }
    }
}
if (-not $pythonExe) { throw 'Python 3.10+ is required. Install Python, then run this launcher again.' }
if (-not $Source) {
    if (Test-Path -LiteralPath (Join-Path $taskRoot 'inputs/a7c-open-plugin-v0.5.0-sd-boot.zip')) { $Source = Join-Path $taskRoot 'inputs/a7c-open-plugin-v0.5.0-sd-boot.zip' }
    elseif (Test-Path -LiteralPath (Join-Path $taskRoot 'upstream/release/v0.3-sd-boot')) { $Source = Join-Path $taskRoot 'upstream' }
    elseif (Test-Path -LiteralPath (Join-Path $taskRoot 'inputs/a7c-open-plugin-v0.4.0-sd-boot.zip')) { $Source = Join-Path $taskRoot 'inputs/a7c-open-plugin-v0.4.0-sd-boot.zip' }
    else {
        Add-Type -AssemblyName System.Windows.Forms
        $dialog = New-Object System.Windows.Forms.OpenFileDialog
        $dialog.Title = 'Select the official full SD-boot release ZIP'
        $dialog.Filter = 'ZIP release (*.zip)|*.zip'
        if ($dialog.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { exit 1 }
        $Source = $dialog.FileName
    }
}
if (-not $Version) {
    $leaf = [System.IO.Path]::GetFileName($Source)
    if ($leaf -match 'v0\.5\.0' -or (Test-Path -LiteralPath (Join-Path $Source 'release/v0.3-sd-boot/sd_card_files/mods/ScreenCal.mod'))) { $Version = 'v0.5.0' }
    else { $Version = 'v0.4.0' }
}
$profile = Join-Path $taskRoot ('profiles/' + $Version + '-fw203.json')
if (-not (Test-Path -LiteralPath $profile)) { throw ('Missing reviewed profile: ' + $profile) }
$index = 1
do { $resultDir = Join-Path $taskRoot ('output/' + $Version + '-fw203-run-' + $index); $index++ } while (Test-Path -LiteralPath $resultDir)
$auditReport = Join-Path $taskRoot 'last-audit.json'
& $pythonExe @prefixArgs (Join-Path $taskRoot 'adapter.py') 'audit' '--source' $Source '--profile' $profile '--report' $auditReport
if ($LASTEXITCODE -ne 0) { Write-Host ('Stopped. Review: ' + $auditReport); exit 2 }
& $pythonExe @prefixArgs (Join-Path $taskRoot 'adapter.py') 'adapt' '--source' $Source '--profile' $profile '--output' $resultDir
if ($LASTEXITCODE -ne 0) { exit 2 }
Write-Host ('Created: ' + $resultDir)
Write-Host 'Offline build only. Camera installation and physical validation are separate steps.'
exit 0
