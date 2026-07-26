@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
  echo ERROR: venv\Scripts\python.exe was not found.
  echo Run: py -3.11 -m venv venv
  echo Then: .\venv\Scripts\python.exe -m pip install -r requirements.txt
  pause
  exit /b 1
)
echo Starting FastAPI on http://127.0.0.1:8000 ...
"venv\Scripts\python.exe" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
pause
