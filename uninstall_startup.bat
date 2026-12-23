@echo off
setlocal
title JARVIS Startup Uninstaller

set "STARTUP_FILE=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\jarvis_startup.bat"
if exist "%STARTUP_FILE%" (
    del "%STARTUP_FILE%"
    echo JARVIS HUD startup registration removed.
) else (
    echo JARVIS HUD startup registration was not found.
)
pause