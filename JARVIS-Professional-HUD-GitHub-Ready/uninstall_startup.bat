@echo off
title JARVIS Startup Uninstaller
echo.
echo ========================================
echo   JARVIS HUD - Startup Removal
echo ========================================
echo.

set "STARTUP_FILE=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\jarvis_startup.bat"

if exist "%STARTUP_FILE%" (
    del "%STARTUP_FILE%"
    echo ✓ JARVIS HUD removed from startup
    echo   System will no longer auto-launch JARVIS
) else (
    echo ! JARVIS HUD startup file not found
    echo   It may have been already removed
)

echo.
echo ========================================
echo   Removal Complete!
echo ========================================
echo.
pause