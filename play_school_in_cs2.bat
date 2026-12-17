@echo off
rem Opens the school map in CS2, flying (noclip), at the front of the school. Steam must be running.
rem Takes about a minute: leave this window alone until it says CS2 is ready.
tasklist | find /i "cs2.exe" >nul && (echo CS2 is already running. Close it, then try again. & pause & exit /b)
cd /d "%~dp0tools"
echo Starting CS2 and loading the school map...
"..\.hammer-mcp\sidecar-venv\Scripts\python.exe" open_cs2.py %*
echo.
echo CS2 is ready. You can close this window.
pause
