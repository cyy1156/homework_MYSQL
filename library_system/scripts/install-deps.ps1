# Install dependencies (mirror + no proxy + prebuilt wheels on Windows)
# Run in library_system: .\scripts\install-deps.ps1
#
# Note: Do NOT splat arrays starting with "-i" in PowerShell - it binds to python.exe, not pip.

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$env:PYTHONUTF8 = "1"
$env:HTTP_PROXY = $null
$env:HTTPS_PROXY = $null
$env:http_proxy = $null
$env:https_proxy = $null
$env:ALL_PROXY = $null

$IndexUrl = "https://pypi.tuna.tsinghua.edu.cn/simple"
$Trusted = @(
    "--trusted-host", "pypi.tuna.tsinghua.edu.cn",
    "--trusted-host", "pypi.org",
    "--trusted-host", "files.pythonhosted.org"
)

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host ">>> Creating venv..."
    python -m venv venv
}

$py = ".\venv\Scripts\python.exe"

function Run-Pip {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$PipRest)
    & $py -m pip @PipRest
    if ($LASTEXITCODE -ne 0) {
        throw "pip failed (exit $LASTEXITCODE). See errors above."
    }
}

Write-Host ">>> Upgrading pip..."
Run-Pip install --upgrade pip --index-url $IndexUrl @Trusted

Write-Host ">>> Installing greenlet (prebuilt wheel only)..."
Run-Pip install "greenlet==3.1.1" "--only-binary=:all:" --index-url $IndexUrl @Trusted

Write-Host ">>> Installing other requirements..."
Run-Pip install -r requirements.txt --index-url $IndexUrl @Trusted

Write-Host ">>> Verifying flask..."
& $py -c "import flask; print('flask', flask.__version__)"
if ($LASTEXITCODE -ne 0) {
    throw "flask still not installed."
}

Write-Host ""
Write-Host ">>> SUCCESS. Next:"
Write-Host "    .\venv\Scripts\Activate.ps1"
Write-Host "    python app.py"
