# Database backup (uses venv Python)
# Run in library_system: .\scripts\backup-db.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$py = ".\venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    $py = "python"
}

& $py ".\scripts\backup_db.py"
if ($LASTEXITCODE -ne 0) {
    throw "backup_db.py failed (exit $LASTEXITCODE)"
}
