@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Quick Git Push Script
REM Автоматический add, commit и push

echo ============================================
echo Git Auto Push
echo ============================================
echo.

REM Проверка изменений
git status --short
if errorlevel 1 (
    echo ERROR: Git repository not found
    pause
    exit /b 1
)

echo.
set /p COMMIT_MSG="Enter commit message: "

if "%COMMIT_MSG%"=="" (
    echo ERROR: Commit message cannot be empty
    pause
    exit /b 1
)

echo.
echo Adding all changes...
git add .

echo.
echo Committing...
git commit -m "%COMMIT_MSG%"

if errorlevel 1 (
    echo.
    echo No changes to commit
    pause
    exit /b 0
)

echo.
echo Pushing to origin...
git push

if errorlevel 1 (
    echo.
    echo ERROR: Push failed
    echo.
    echo Possible reasons:
    echo - Remote not configured (run git_setup_remote.bat)
    echo - No internet connection
    echo - Authentication error
    pause
    exit /b 1
)

echo.
echo ============================================
echo Success! Changes pushed to GitHub
echo ============================================
echo.
pause
