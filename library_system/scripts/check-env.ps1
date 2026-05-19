# Verify venv dependencies
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$py = ".\venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "FAIL: venv not found. Run .\scripts\install-deps.ps1 first"
    exit 1
}

& $py -c "import flask; import flask_sqlalchemy; import flask_login; import pymysql; print('OK: flask', flask.__version__)"
if ($LASTEXITCODE -eq 0) {
    Write-Host "Environment is ready. Run: python app.py"
} else {
    Write-Host "FAIL: missing packages. Run: .\scripts\install-deps.ps1"
    exit 1
}
