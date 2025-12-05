@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Uninstall Log Monitor Service
REM Must be run as Administrator

echo ============================================
echo Uninstalling Log Monitor Service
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

set INSTALL_DIR=%ProgramFiles%\LogMonitorService

REM Check if service exists
sc query LogMonitorService >nul 2>&1
if errorlevel 1 (
    echo Service not found. It may already be uninstalled.
) else (
    echo Stopping service...
    net stop LogMonitorService
    
    echo.
    echo Removing service...
    "%INSTALL_DIR%\LogMonitorService.exe" --service remove
    
    if errorlevel 1 (
        echo Warning: Service removal returned an error
    ) else (
        echo Service removed successfully
    )
)

echo.
echo Removing installation directory...
if exist "%INSTALL_DIR%" (
    rmdir /S /Q "%INSTALL_DIR%"
    echo Installation directory removed
) else (
    echo Installation directory not found
)

echo.
echo ============================================
echo Uninstall complete!
echo ============================================
echo.
pause
