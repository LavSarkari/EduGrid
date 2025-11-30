#!/usr/bin/env pwsh
<#
init-dev.ps1
PowerShell script to initialize the EduGrid development environment on Windows.

What it does:
- Installs frontend `npm` dependencies (runs `npm install` in repo root)
- Creates a Python virtualenv at `backend\venv` and installs `backend/requirements.txt`
- Copies `backend/.env.example` -> `backend/.env` (if missing) or writes a minimal `.env`
- Creates frontend `.env.local` with `NEXT_PUBLIC_API_URL` (if missing)
- Runs Django migrations and `init_data` using the venv Python

#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $scriptPath
Write-Host "Initializing EduGrid dev environment in: $root"
Set-Location $root

if (Test-Path "package.json") {
    Write-Host "Installing frontend dependencies (npm)..."
    npm install
} else {
    Write-Warning "package.json not found in repo root. Skipping npm install."
}

Write-Host "Setting up backend virtualenv..."
if (-not (Test-Path "backend\venv")) {
    python -m venv backend\venv
} else {
    Write-Host "backend\venv already exists; reusing."
}

$venvPip = Join-Path $root 'backend\venv\Scripts\pip.exe'
$venvPython = Join-Path $root 'backend\venv\Scripts\python.exe'
if (Test-Path $venvPip) {
    Write-Host "Installing backend Python dependencies..."
    & $venvPip install --upgrade pip
    & $venvPip install -r backend\requirements.txt
} else {
    Write-Warning "pip not found in venv. Ensure Python is on PATH and venv was created successfully."
}

Write-Host "Ensuring backend .env exists..."
if (-not (Test-Path "backend\.env")) {
    if (Test-Path "backend\.env.example") {
        Copy-Item "backend\.env.example" "backend\.env"
        Write-Host "Copied backend\.env.example -> backend\.env"
    } else {
        @"
SECRET_KEY=change-me
DEBUG=True
DATABASE_URL=sqlite:///./edugrid.db
CORS_ORIGINS=http://localhost:3000
"@ | Out-File -Encoding utf8 backend\.env
        Write-Host "Wrote minimal backend\.env"
    }
} else {
    Write-Host "backend\.env already exists; leaving it unchanged."
}

Write-Host "Ensuring frontend .env.local exists..."
if (-not (Test-Path ".env.local")) {
    "NEXT_PUBLIC_API_URL=http://localhost:8000" | Out-File -Encoding utf8 .env.local
    Write-Host "Created .env.local with NEXT_PUBLIC_API_URL=http://localhost:8000"
} else {
    Write-Host ".env.local already exists; leaving it unchanged."
}

if (Test-Path $venvPython) {
    Push-Location backend
    Write-Host "Running Django migrations and init_data (using venv Python)..."
    & $venvPython manage.py migrate
    & $venvPython manage.py init_data
    Pop-Location
} else {
    Write-Warning "Cannot run Django manage commands: venv Python not found at $venvPython"
}

Write-Host "Initialization complete. Start frontend: `npm run dev`. Start backend: run 'backend\\start.bat' or 'backend\\venv\\Scripts\\python.exe manage.py runserver'"
