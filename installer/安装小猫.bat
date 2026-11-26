@echo off
rem Pixel Cat installer launcher - double click to run
if not exist "%~dp0install.ps1" (
    echo install.ps1 not found.
    pause
    exit /b 1
)
powershell -NoProfile -STA -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0install.ps1" %*
