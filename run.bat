@echo off
REM Campus Navigator - Launch Script for Windows
REM This script sets up and runs the application

echo.
echo ========================================
echo    Campus Navigator - Chat Directions
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version

echo.
echo [2/4] Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [3/4] Starting Flask server...
echo.
echo ========================================
echo    Server starting on http://localhost:5000
echo    Open your browser to access the app
echo ========================================
echo.

python app.py
