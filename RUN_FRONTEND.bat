@echo off
cd /d "%~dp0frontend-react"
if not exist package.json (
  echo package.json not found.
  pause
  exit /b 1
)
if not exist node_modules call npm install
call npm run dev
pause
