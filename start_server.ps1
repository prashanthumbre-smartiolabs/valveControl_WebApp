param(
    [switch]$InstallDeps,
    [switch]$UseVenv
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

if ($UseVenv) {
    if (-not (Test-Path ".venv")) {
        Write-Host "Creating virtual environment..."
        python -m venv .venv
    }

    $venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
    if (-not (Test-Path $venvPython)) {
        throw "Virtual environment Python not found at $venvPython"
    }

    if ($InstallDeps) {
        Write-Host "Installing dependencies into virtual environment..."
        & $venvPython -m pip install -r requirements.txt
    }

    Write-Host "Starting Flask server with virtual environment Python..."
    & $venvPython web_app.py
    exit $LASTEXITCODE
}

if ($InstallDeps) {
    Write-Host "Installing dependencies..."
    python -m pip install -r requirements.txt
}

Write-Host "Starting Flask server..."
python web_app.py
exit $LASTEXITCODE
