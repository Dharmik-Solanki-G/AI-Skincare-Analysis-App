# AI Skincare Analysis App - Windows Setup Script
# Run: .\setup.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AI Skincare Analysis App - Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/5] Checking Python..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python not found. Please install Python 3.10+ from https://python.org" -ForegroundColor Red
    exit 1
}
Write-Host "Found: $pythonVersion" -ForegroundColor Green

# Check Ollama
Write-Host ""
Write-Host "[2/5] Checking Ollama..." -ForegroundColor Yellow
$ollamaCheck = ollama --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Ollama not found. Please install from https://ollama.ai/download" -ForegroundColor Red
    exit 1
}
Write-Host "Found: Ollama installed" -ForegroundColor Green

# Install dependencies
Write-Host ""
Write-Host "[3/5] Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    exit 1
}
Write-Host "Dependencies installed!" -ForegroundColor Green

# Pull Ollama models
Write-Host ""
Write-Host "[4/5] Downloading AI models (this may take a while)..." -ForegroundColor Yellow
Write-Host "Pulling minicpm-v:8b..." -ForegroundColor Gray
ollama pull minicpm-v:8b
Write-Host "Pulling deepseek-r1:8b..." -ForegroundColor Gray
ollama pull deepseek-r1:8b
Write-Host "Models downloaded!" -ForegroundColor Green

# Start application
Write-Host ""
Write-Host "[5/5] Starting application..." -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "  Open: http://localhost:8501" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

streamlit run app.py
