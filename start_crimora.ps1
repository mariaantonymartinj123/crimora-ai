$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "`nCrimora AI startup" -ForegroundColor Cyan
Write-Host "Project: $ProjectRoot`n"

$Python = Join-Path $ProjectRoot "venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    Write-Host "Python virtual environment was not found." -ForegroundColor Yellow
    Write-Host "Create it with: py -3.11 -m venv venv"
    Write-Host "Then install: .\venv\Scripts\python.exe -m pip install -r requirements.txt"
    exit 1
}

try {
    Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 3 | Out-Null
    Write-Host "Ollama: already running" -ForegroundColor Green
} catch {
    if (Get-Command ollama -ErrorAction SilentlyContinue) {
        Write-Host "Ollama: starting service..." -ForegroundColor Yellow
        Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Minimized
        Start-Sleep -Seconds 3
    } else {
        Write-Host "Ollama is not available in PATH. AI chat will use its existing fallback behavior." -ForegroundColor Yellow
    }
}

$BackendCommand = "Set-Location '$ProjectRoot'; & '$Python' -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000"
Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $BackendCommand
Write-Host "Backend terminal started: http://127.0.0.1:8000" -ForegroundColor Green

$FrontendRoot = Join-Path $ProjectRoot "frontend-react"
if (-not (Test-Path (Join-Path $FrontendRoot "package.json"))) {
    Write-Host "frontend-react\package.json was not found." -ForegroundColor Red
    exit 1
}

$FrontendCommand = "Set-Location '$FrontendRoot'; if (-not (Test-Path 'node_modules')) { npm install }; npm run dev"
Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $FrontendCommand
Write-Host "Frontend terminal started: http://127.0.0.1:5173" -ForegroundColor Green

Start-Sleep -Seconds 4
Start-Process "http://127.0.0.1:5173"
Write-Host "`nSwagger: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
Write-Host "Frontend: http://127.0.0.1:5173`n" -ForegroundColor Cyan
