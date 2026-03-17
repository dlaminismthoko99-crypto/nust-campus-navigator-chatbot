#!/bin/bash

# Campus Navigator - Launch Script for macOS/Linux
# This script sets up and runs the application

echo ""
echo "========================================"
echo "   Campus Navigator - Chat Directions"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python from https://www.python.org/downloads/"
    exit 1
fi

echo "[1/4] Checking Python installation..."
python3 --version

echo ""
echo "[2/4] Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo ""
echo "[3/4] Starting Flask server..."
echo ""
echo "========================================"
echo "   Server starting on http://localhost:5000"
echo "   Open your browser to access the app"
echo "========================================"
echo ""

python3 app.py
