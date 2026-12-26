@echo off
setlocal
title Esportazione driver dal sistema Windows attivo

fltmc >nul 2>&1
if errorlevel 1 (
    PowerShell.exe -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

PowerShell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Esporta-DriverSistemaAttivo.ps1"
set "ScriptExitCode=%ERRORLEVEL%"
echo.
if not "%ScriptExitCode%"=="0" echo Lo script si e concluso con il codice %ScriptExitCode%.
pause
exit /b %ScriptExitCode%
