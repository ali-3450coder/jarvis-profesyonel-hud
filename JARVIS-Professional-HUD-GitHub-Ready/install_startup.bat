@echo off
title JARVIS Startup Installer
echo.
echo ========================================
echo   JARVIS HUD - Startup Installation
echo ========================================
echo.

REM Get current directory
set "CURRENT_DIR=%~dp0"
set "CURRENT_DIR=%CURRENT_DIR:~0,-1%"

echo Installing JARVIS HUD to startup...
echo Current directory: %CURRENT_DIR%

REM Create startup batch file
set "STARTUP_FILE=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\jarvis_startup.bat"

echo @echo off > "%STARTUP_FILE%"
echo cd /d "%CURRENT_DIR%" >> "%STARTUP_FILE%"
echo python JARVIS_Professional_HUD.py >> "%STARTUP_FILE%"

echo.
echo ========================================
echo   Installation Complete!
echo ========================================
echo.
echo JARVIS HUD will now start automatically
echo when Windows boots up.
echo.
echo To uninstall, run: uninstall_startup.bat
echo.
pause