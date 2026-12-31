@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1"
if errorlevel 1 (
    echo Installation failed. Check the messages above.
    pause
    exit /b 1
)
echo Open DataNotebook from your desktop.
pause
