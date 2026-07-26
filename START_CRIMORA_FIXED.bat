@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0START_CRIMORA_FIXED.ps1"
if errorlevel 1 pause
