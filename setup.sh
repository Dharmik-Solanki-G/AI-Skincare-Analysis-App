#!/bin/bash
# AI Skincare Analysis App - Linux/Mac Setup Script
# Run: chmod +x setup.sh && ./setup.sh

echo "========================================"
echo "  AI Skincare Analysis App - Setup"
echo "========================================"
echo ""

# Check Python
echo "[1/5] Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python not found. Please install Python 3.10+"
    exit 1
fi
python3 --version

# Check Ollama
echo ""
echo "[2/5] Checking Ollama..."
if ! command -v ollama &> /dev/null; then
    echo "ERROR: Ollama not found."
    echo "Install with: curl -fsSL https://ollama.ai/install.sh | sh"
    exit 1
fi
echo "Ollama installed!"

# Install dependencies
echo ""
echo "[3/5] Installing Python dependencies..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "Dependencies installed!"

# Pull Ollama models
echo ""
echo "[4/5] Downloading AI models (this may take a while)..."
echo "Pulling minicpm-v:8b..."
ollama pull minicpm-v:8b
echo "Pulling deepseek-r1:8b..."
ollama pull deepseek-r1:8b
echo "Models downloaded!"

# Start application
echo ""
echo "[5/5] Starting application..."
echo ""
echo "========================================"
echo "  Setup Complete!"
echo "  Open: http://localhost:8501"
echo "========================================"
echo ""

streamlit run app.py
