@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Start Log Monitor Web Interface

echo ============================================
echo Starting Log Monitor Web Interface
echo ============================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt >nul 2>&1

echo.
echo Starting web server...
echo.
echo ============================================
echo Web interface will open at:
echo http://localhost:5000
echo ============================================
echo.
echo Press Ctrl+C to stop the server
echo.

python web_server.py

pause
