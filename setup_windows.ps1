param(
    [switch]$WithNarration
)

$ErrorActionPreference = "Stop"
Write-Host "=== ASQ Motion Studio — Portable Windows Setup ===" -ForegroundColor Cyan

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Warning "FFmpeg not found on PATH. Install via: winget install Gyan.FFmpeg"
}

$venvDir = Join-Path $PSScriptRoot ".venv"

if (Get-Command uv -ErrorAction SilentlyContinue) {
    Write-Host "Using uv to create Python virtual environment..."
    uv venv $venvDir
    uv pip install --python "$venvDir\Scripts\python.exe" -r (Join-Path $PSScriptRoot "requirements.txt")
    if ($WithNarration) {
        uv pip install --python "$venvDir\Scripts\python.exe" -r (Join-Path $PSScriptRoot "requirements-narration.txt")
    }
} else {
    Write-Host "Using standard python venv..."
    python -m venv $venvDir
    & "$venvDir\Scripts\python.exe" -m pip install --upgrade pip
    & "$venvDir\Scripts\python.exe" -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")
    if ($WithNarration) {
        & "$venvDir\Scripts\python.exe" -m pip install -r (Join-Path $PSScriptRoot "requirements-narration.txt")
    }
}

Write-Host "Setup complete! Run examples with: .\.venv\Scripts\python.exe" -ForegroundColor Green
