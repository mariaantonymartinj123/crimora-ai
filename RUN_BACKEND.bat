@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo Virtual environment missing. Create venv and install requirements first.
  pause
  exit /b 1
)
"venv\Scripts\python.exe" -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
pause
