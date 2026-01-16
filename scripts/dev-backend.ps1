# Backend development startup script for Windows PowerShell

Write-Host "Setting up Python backend environment..." -ForegroundColor Green

# Check Python version
python --version

# Create virtual environment if it doesn't exist
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\.venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Create necessary directories
New-Item -ItemType Directory -Force -Path data | Out-Null
New-Item -ItemType Directory -Force -Path logs | Out-Null
New-Item -ItemType Directory -Force -Path config/models | Out-Null
New-Item -ItemType Directory -Force -Path config/rules | Out-Null

# Copy .env.example if .env doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "Please edit .env with your configuration"
}

# Start backend server
Write-Host ""
Write-Host "Starting FastAPI backend server on http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "API documentation available at http://127.0.0.1:8000/docs" -ForegroundColor Green
Write-Host ""

uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
