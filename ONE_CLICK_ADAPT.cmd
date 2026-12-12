@echo off
chcp 65001 >nul
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Run-Adapter.ps1" -Source "%~1" -Version "%~2"
set "RESULT=%ERRORLEVEL%"
pause
exit /b %RESULT%
