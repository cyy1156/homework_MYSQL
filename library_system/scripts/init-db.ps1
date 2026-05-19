# Initialize MySQL database (works with Chinese paths in project folder)
# Run in library_system: .\scripts\init-db.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$py = ".\venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    $py = "python"
}

if (-not (Test-Path ".\.env")) {
    Write-Host "WARNING: .env not found. Copy .env.example and set DB_PASSWORD first."
}

Write-Host ">>> Using Python to run SQL (no mysql CLI / no Chinese path issue)..."
& $py ".\scripts\init_db.py"
if ($LASTEXITCODE -ne 0) {
    throw "init_db.py failed (exit $LASTEXITCODE)"
}
