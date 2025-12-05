@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Build script for Log Monitor Service
REM This creates a standalone .exe file

echo ============================================
echo Building Log Monitor Service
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
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Installing PyInstaller...
pip install pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller
    pause
    exit /b 1
)

echo.
echo Building executable...
pyinstaller --clean log_monitor.spec
if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo ============================================
echo Build completed successfully!
echo ============================================
echo.
echo Executable location: dist\LogMonitorService.exe
echo.
echo Next steps:
echo 1. Edit config.json with your settings
echo 2. Run install_service.bat to install as Windows Service
echo.
pause
