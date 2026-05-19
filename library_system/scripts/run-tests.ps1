# Run automated tests (requires MySQL + seeded data)
# Usage: .\scripts\run-tests.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$py = ".\venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "WARNING: venv not found, using system python"
    $py = "python"
}

if (-not (Test-Path ".\venv\Scripts\pytest.exe")) {
    Write-Host ">>> Installing pytest ..."
    & $py -m pip install -r requirements-dev.txt -q
}

Write-Host ">>> Running pytest (integration tests need library_db)..."
& $py -m pytest tests/
exit $LASTEXITCODE
