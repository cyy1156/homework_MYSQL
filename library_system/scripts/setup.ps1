# Setup script - run in library_system folder: .\scripts\setup.ps1
$ErrorActionPreference = "Stop"

# UTF-8 console output (reduce Chinese garbled text in PowerShell)
try {
    chcp 65001 | Out-Null
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    $OutputEncoding = [System.Text.Encoding]::UTF8
} catch {}

$env:PYTHONUTF8 = "1"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host ">>> Project dir: $Root"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Error "python not found. Please install Python 3.9+"
}

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    python -m venv venv
}
& "$Root\scripts\install-deps.ps1"

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host ">>> Created .env - please edit DB_PASSWORD inside"
}

Write-Host ">>> Done. Start:"
Write-Host "    .\venv\Scripts\Activate.ps1"
Write-Host "    python app.py"
