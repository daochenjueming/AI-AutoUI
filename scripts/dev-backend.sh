#!/bin/bash
# Backend development startup script for Linux/macOS

set -e

echo "Setting up Python backend environment..."

# Check Python version
python --version

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
mkdir -p data logs config/models config/rules

# Copy .env.example if .env doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env with your configuration"
fi

# Start backend server
echo ""
echo "Starting FastAPI backend server on http://127.0.0.1:8000"
echo "API documentation available at http://127.0.0.1:8000/docs"
echo ""

uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
