@echo off
rem Opens the_school.vmap in CS2 Hammer. Close CS2 first. Steam must be running.
tasklist | find /i "cs2.exe" >nul && (echo CS2 is already running. Close it, then try again. & pause & exit /b)
start "" /D "E:\SteamLibrary\steamapps\common\Counter-Strike Global Offensive\game\bin\win64" "E:\SteamLibrary\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\cs2.exe" -addon the -tools -asset maps/the_school.vmap
