@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Quick Commit and Push
REM Для быстрых изменений с коротким сообщением

echo ============================================
echo Quick Git Commit
echo ============================================
echo.

REM Показать статус
git status --short

echo.
echo Quick commit options:
echo 1. Fix bug
echo 2. Add feature
echo 3. Update docs
echo 4. Refactor code
echo 5. Custom message
echo.

set /p CHOICE="Select (1-5): "

if "%CHOICE%"=="1" set MSG=Fix: bug fix
if "%CHOICE%"=="2" set MSG=Add: new feature
if "%CHOICE%"=="3" set MSG=Docs: update documentation
if "%CHOICE%"=="4" set MSG=Refactor: code improvements
if "%CHOICE%"=="5" (
    set /p MSG="Enter message: "
)

if "%MSG%"=="" (
    echo ERROR: Invalid choice
    pause
    exit /b 1
)

echo.
echo Commit message: %MSG%
echo.

git add .
git commit -m "%MSG%"
git push

if errorlevel 1 (
    echo.
    echo ERROR: Failed to push
    pause
    exit /b 1
)

echo.
echo ============================================
echo Success!
echo ============================================
pause
