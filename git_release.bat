@echo off
REM Copyright (c) 2025 Serik Muftakhidinov
REM All rights reserved.
REM Git Release Script
REM Создание тега и автоматический запуск GitHub Actions для релиза

echo ============================================
echo Create Release Tag
echo ============================================
echo.

REM Показать текущие теги
echo Current tags:
git tag
echo.

set /p VERSION="Enter version (e.g., 1.0.0): "

if "%VERSION%"=="" (
    echo ERROR: Version cannot be empty
    pause
    exit /b 1
)

REM Добавить v к версии если нет
echo %VERSION% | findstr /b "v" >nul
if errorlevel 1 (
    set TAG=v%VERSION%
) else (
    set TAG=%VERSION%
)

echo.
set /p RELEASE_MSG="Enter release message (optional): "

if "%RELEASE_MSG%"=="" (
    set RELEASE_MSG=Release %TAG%
)

echo.
echo ============================================
echo Creating tag: %TAG%
echo Message: %RELEASE_MSG%
echo ============================================
echo.

REM Убедиться что все изменения закоммичены
git status --short | findstr "^" >nul
if not errorlevel 1 (
    echo WARNING: You have uncommitted changes!
    echo.
    set /p CONTINUE="Continue anyway? (y/n): "
    if /i not "%CONTINUE%"=="y" (
        echo Cancelled
        pause
        exit /b 0
    )
)

echo.
echo Creating tag...
git tag -a %TAG% -m "%RELEASE_MSG%"

if errorlevel 1 (
    echo ERROR: Failed to create tag
    pause
    exit /b 1
)

echo.
echo Pushing tag to GitHub...
git push origin %TAG%

if errorlevel 1 (
    echo ERROR: Failed to push tag
    echo.
    echo Deleting local tag...
    git tag -d %TAG%
    pause
    exit /b 1
)

echo.
echo ============================================
echo Success! Release %TAG% created
echo ============================================
echo.
echo GitHub Actions will now:
echo 1. Build LogMonitorService.exe
echo 2. Create ZIP archive
echo 3. Publish release on GitHub
echo.
echo Check progress at:
echo https://github.com/leitoxa/log-monitor-service/actions
echo.
pause
