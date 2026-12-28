param([string]$ExecutablePath = "", [int]$StartupTimeoutSeconds = 12)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$AppScript = Join-Path $Root "webtn_internet_monitor.py"
if (-not $ExecutablePath -and -not (Test-Path $AppScript)) { throw "Application entry point not found: $AppScript" }
if ($ExecutablePath -and -not (Test-Path $ExecutablePath)) { throw "Executable not found: $ExecutablePath" }
$Python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $ExecutablePath -and -not $Python) { throw "Python was not found. Install Python 3.11+ and add it to PATH." }
$TestData = Join-Path $env:TEMP ("WEBTN-InternetMonitor-Smoke-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $TestData | Out-Null
$env:LOCALAPPDATA = $TestData
$env:QT_QPA_PLATFORM = "offscreen"
$env:PYTHONDONTWRITEBYTECODE = "1"
$FileName = if ($ExecutablePath) { (Resolve-Path $ExecutablePath).Path } else { $Python }
$Arguments = if ($ExecutablePath) { @("--background") } else { @("`"$AppScript`"", "--background") }
$Process = $null
try {
    Write-Host "Starting WEBTN Internet Monitor in isolated smoke-test mode..."
    $Process = Start-Process -FilePath $FileName -ArgumentList $Arguments -WorkingDirectory $Root -PassThru -WindowStyle Hidden
    Start-Sleep -Seconds $StartupTimeoutSeconds
    $Process.Refresh()
    if ($Process.HasExited) { throw "Application exited during startup (exit code: $($Process.ExitCode))." }
    Write-Host "PASS: application process remained active for $StartupTimeoutSeconds seconds."
    Write-Host "PASS: test data was isolated under $TestData."
} finally {
    if ($Process -and -not $Process.HasExited) {
        Stop-Process -Id $Process.Id -Force -ErrorAction SilentlyContinue
        Wait-Process -Id $Process.Id -Timeout 5 -ErrorAction SilentlyContinue
    }
    Remove-Item -LiteralPath $TestData -Recurse -Force -ErrorAction SilentlyContinue
}
Write-Host "Runtime smoke test completed."
