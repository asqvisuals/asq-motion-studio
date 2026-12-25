param(
    [switch]$WithNarration
)

$ErrorActionPreference = "Stop"
Write-Host "=== ASQ Motion Studio — Portable Windows Setup ===" -ForegroundColor Cyan

# Check external media tools explicitly
$hasFfmpeg = [bool](Get-Command ffmpeg -ErrorAction SilentlyContinue)
$hasFfprobe = [bool](Get-Command ffprobe -ErrorAction SilentlyContinue)
if (-not $hasFfmpeg) {
    Write-Warning "FFmpeg was not found on PATH. Video encoding and audio mastering will fail until installed (e.g., winget install Gyan.FFmpeg)."
}
if (-not $hasFfprobe) {
    Write-Warning "FFprobe was not found on PATH. QA verification checks will fail until installed (included with Gyan.FFmpeg)."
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
if (-not ($hasFfmpeg -and $hasFfprobe)) {
    Write-Warning "Reminder: install FFmpeg & FFprobe and reopen PowerShell before rendering examples."
}
