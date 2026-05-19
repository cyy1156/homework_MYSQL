# Phase 4 DB migration (borrow.notice_remark)
# Run in library_system: .\scripts\migrate-phase4.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$py = ".\venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "WARNING: venv not found, using system python. Run: python -m venv venv; .\venv\Scripts\pip install -r requirements.txt"
    $py = "python"
}

if (-not (Test-Path ".\.env")) {
    Write-Host "WARNING: .env not found. Copy .env.example and set DB_PASSWORD first."
}

Write-Host ">>> Phase 4 migration (notice_remark)..."
& $py ".\scripts\migrate_phase4.py"
if ($LASTEXITCODE -ne 0) {
    throw "migrate_phase4.py failed (exit $LASTEXITCODE)"
}
