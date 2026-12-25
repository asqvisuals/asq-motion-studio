param(
    [switch]$WithNarration
)

$ErrorActionPreference = "Stop"
Write-Host "=== ASQ Motion Studio — Portable Windows Setup ===" -ForegroundColor Cyan

# Require external media tools before creating venv or reporting success
$missingTools = @()
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    $missingTools += "ffmpeg"
}
if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
    $missingTools += "ffprobe"
}
if ($missingTools.Count -gt 0) {
    $list = $missingTools -join ", "
    Write-Error "Missing required tool(s) on PATH: $list. Install FFmpeg/FFprobe (e.g., winget install Gyan.FFmpeg), reopen PowerShell, and re-run setup_windows.ps1."
    exit 1
}

function Invoke-Checked {
    param(
        [string]$Label,
        [scriptblock]$Command
    )
    & $Command
    if ($LASTEXITCODE -ne 0) {
        Write-Error "$Label failed with exit code $LASTEXITCODE. Setup did not complete."
        exit $LASTEXITCODE
    }
}

$venvDir = Join-Path $PSScriptRoot ".venv"
$venvPy = Join-Path $venvDir "Scripts\python.exe"
$reqCore = Join-Path $PSScriptRoot "requirements.txt"
$reqNarr = Join-Path $PSScriptRoot "requirements-narration.txt"

if (Get-Command uv -ErrorAction SilentlyContinue) {
    Write-Host "Using uv to create virtual environment..."
    Invoke-Checked "uv venv" { uv venv $venvDir }
    Invoke-Checked "Install core dependencies" { uv pip install --python $venvPy -r $reqCore }
    if ($WithNarration) {
        Invoke-Checked "Install optional narration dependencies" { uv pip install --python $venvPy -r $reqNarr }
    }
} else {
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        Write-Error "Neither 'uv' nor 'python' was found on PATH. Install Python 3.12+ first."
        exit 1
    }
    Write-Host "Using standard python venv..."
    Invoke-Checked "python -m venv" { python -m venv $venvDir }
    Invoke-Checked "Upgrade pip" { & $venvPy -m pip install --upgrade pip }
    Invoke-Checked "Install core dependencies" { & $venvPy -m pip install -r $reqCore }
    if ($WithNarration) {
        Invoke-Checked "Install optional narration dependencies" { & $venvPy -m pip install -r $reqNarr }
    }
}

if (-not (Test-Path $venvPy)) {
    Write-Error "Expected virtual environment interpreter not found at $venvPy."
    exit 1
}

Write-Host "Setup complete! Run examples with: .\.venv\Scripts\python.exe" -ForegroundColor Green
