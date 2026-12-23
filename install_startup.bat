@echo off
setlocal
title JARVIS Startup Installer

set "STARTUP_FILE=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\jarvis_startup.bat"
set "PROJECT_DIR=%~dp0"
set "PROJECT_DIR=%PROJECT_DIR:~0,-1%"

(
  echo @echo off
  echo cd /d "%PROJECT_DIR%"
  echo start "" py -3 "%PROJECT_DIR%\JARVIS_Professional_HUD.py"
) > "%STARTUP_FILE%"

echo JARVIS HUD startup registration created:
echo %STARTUP_FILE%
pause