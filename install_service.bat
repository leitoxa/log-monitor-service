@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Install Log Monitor Service as Windows Service
REM Must be run as Administrator

echo ============================================
echo Installing Log Monitor Service
echo ============================================
echo.

REM Check for admin rights
net session >nul 2>&1
if errorlevel 1 (
    echo ERROR: This script must be run as Administrator
    echo Right-click and select "Run as administrator"
    pause
    exit /b 1
)

REM Check if executable exists
if not exist "dist\LogMonitorService.exe" (
    echo ERROR: LogMonitorService.exe not found in dist folder
    echo Please run build.bat first to create the executable
    pause
    exit /b 1
)

REM Check if config.json exists
if not exist "config.json" (
    echo ERROR: config.json not found
    echo Please create config.json with your settings
    pause
    exit /b 1
)

REM Copy files to installation directory
set INSTALL_DIR=%ProgramFiles%\LogMonitorService
echo Installing to: %INSTALL_DIR%
echo.

if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo Copying files...
copy /Y "dist\LogMonitorService.exe" "%INSTALL_DIR%\"
copy /Y "config.json" "%INSTALL_DIR%\"

echo.
echo Installing Windows Service...
"%INSTALL_DIR%\LogMonitorService.exe" --service install

if errorlevel 1 (
    echo ERROR: Service installation failed
    pause
    exit /b 1
)

echo.
echo Setting service to start automatically...
sc config LogMonitorService start= auto

echo.
echo Starting service...
net start LogMonitorService

echo.
echo ============================================
echo Service installed successfully!
echo ============================================
echo.
echo Service Name: LogMonitorService
echo Installation Path: %INSTALL_DIR%
echo.
echo To manage the service:
echo - Services.msc (Windows Services Manager)
echo - net start LogMonitorService
echo - net stop LogMonitorService
echo.
echo To uninstall, run: uninstall_service.bat
echo.
pause
