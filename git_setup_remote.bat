@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Setup Git Remote
REM Настройка подключения к GitHub репозиторию

echo ============================================
echo Setup GitHub Remote
echo ============================================
echo.

REM Проверить существующий remote
git remote -v

echo.
echo Enter your GitHub repository URL
echo Example: https://github.com/username/log-monitor-service.git
echo.
set /p REPO_URL="GitHub URL: "

if "%REPO_URL%"=="" (
    echo ERROR: URL cannot be empty
    pause
    exit /b 1
)

echo.
echo Checking if remote 'origin' exists...
git remote get-url origin >nul 2>&1

if not errorlevel 1 (
    echo Remote 'origin' already exists
    echo.
    set /p OVERWRITE="Update remote URL? (y/n): "
    if /i not "%OVERWRITE%"=="y" (
        echo Cancelled
        pause
        exit /b 0
    )
    
    echo.
    echo Updating remote URL...
    git remote set-url origin %REPO_URL%
) else (
    echo.
    echo Adding remote 'origin'...
    git remote add origin %REPO_URL%
)

if errorlevel 1 (
    echo ERROR: Failed to configure remote
    pause
    exit /b 1
)

echo.
echo Renaming branch to 'main'...
git branch -M main

echo.
echo ============================================
echo Remote configured successfully!
echo ============================================
echo.
echo Remote URL: %REPO_URL%
echo.
echo Next steps:
echo 1. Run git_push.bat to push your code
echo 2. Run git_release.bat to create a release
echo.
pause
