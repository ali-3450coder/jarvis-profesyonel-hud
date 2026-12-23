@echo off
setlocal
cd /d "%~dp0"

py -3 JARVIS_Professional_HUD.py
if errorlevel 1 (
    python JARVIS_Professional_HUD.py
)
exit /b %errorlevel%