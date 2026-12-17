@echo off
cd /d "%~dp0tools"
"..\.hammer-mcp\sidecar-venv\Scripts\python.exe" build.py assets %*
pause
