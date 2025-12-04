@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Build Installer with Inno Setup
REM Требуется установленный Inno Setup: https://jrsoftware.org/isdl.php

echo ============================================
echo Building Installer for Log Monitor Service
echo ============================================
echo.

REM Проверка наличия Inno Setup
set ISCC="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist %ISCC% (
    set ISCC="C:\Program Files\Inno Setup 6\ISCC.exe"
)

if not exist %ISCC% (
    echo ERROR: Inno Setup not found!
    echo.
    echo Please install Inno Setup from:
    echo https://jrsoftware.org/isdl.php
    echo.
    pause
    exit /b 1
)

REM Проверка наличия .exe файла
if not exist "dist\LogMonitorService.exe" (
    echo WARNING: LogMonitorService.exe not found in dist folder
    echo.
    set /p BUILD="Build it now? (y/n): "
    if /i "%BUILD%"=="y" (
        echo.
        echo Building executable...
        call build.bat
        if errorlevel 1 (
            echo ERROR: Build failed
            pause
            exit /b 1
        )
    ) else (
        echo.
        echo ERROR: Cannot create installer without .exe file
        echo Please run build.bat first
        pause
        exit /b 1
    )
)

echo.
echo Building installer with Inno Setup...
echo.

%ISCC% setup.iss

if errorlevel 1 (
    echo.
    echo ERROR: Installer build failed
    pause
    exit /b 1
)

echo.
echo ============================================
echo Installer built successfully!
echo ============================================
echo.
echo Output: output\LogMonitorService-Setup-v1.0.0.exe
echo.
echo You can now distribute this installer file.
echo Users will be able to install the service with all dependencies.
echo.
pause
