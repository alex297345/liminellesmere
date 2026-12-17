@echo off
rem Puts the public notes site online (once). You sign in to Cloudflare and choose your own password.
cd /d "%~dp0notes_site"
"%~dp0.hammer-mcp\sidecar-venv\Scripts\python.exe" setup_online.py
pause
