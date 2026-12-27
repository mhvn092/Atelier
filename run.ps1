# Starts the local Outfit Picker (serves both API and built React UI on http://127.0.0.1:8000)
$ErrorActionPreference = "Stop"

if (-not (Test-Path "frontend\dist\index.html")) {
    Write-Host "Building frontend..." -ForegroundColor Cyan
    Push-Location frontend
    npm install
    npm run build
    Pop-Location
}

Write-Host "Starting Atelier Outfit Picker at http://127.0.0.1:8000 ..." -ForegroundColor Green
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
