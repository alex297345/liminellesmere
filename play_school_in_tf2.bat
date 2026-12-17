@echo off
rem Opens the newest school map (koth_school_aNN) in TF2. Steam must be running.
rem For the 3-point control point version: play_school_in_tf2.bat cp
rem To open an older one, give its name: play_school_in_tf2.bat koth_school_a21
setlocal
set "MAPS=F:\SteamLibrary\steamapps\common\Team Fortress 2\tf\maps"
set "MAP=%~1"
set "KIND=koth"
if /i "%MAP%"=="cp" (set "KIND=cp" & set "MAP=")
if "%MAP%"=="" for /f "delims=" %%m in ('powershell -NoProfile -Command "(Get-ChildItem '%MAPS%\%KIND%_school_a*.bsp' | Sort-Object LastWriteTime | Select-Object -Last 1).BaseName"') do set "MAP=%%m"
if "%MAP%"=="" (echo No %KIND%_school map found in %MAPS% & pause & exit /b)
if not exist "%MAPS%\%MAP%.bsp" (echo %MAP%.bsp is not in %MAPS% & pause & exit /b)
tasklist | find /i "tf_win64.exe" >nul && (echo TF2 is already running. In its console type these two lines: & echo     sv_lan 1 & echo     map %MAP% & pause & exit /b)
echo Starting TF2 on %MAP%...
rem sv_lan 1: your own test server skips Steam's login check, which otherwise kicks you after ~30 s ("Invalid STEAM UserID Ticket")
start "" "C:\Program Files (x86)\Steam\steam.exe" -applaunch 440 -novid +sv_lan 1 +map %MAP%
