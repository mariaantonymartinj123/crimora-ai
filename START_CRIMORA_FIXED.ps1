$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "`nStarting Crimora AI..." -ForegroundColor Cyan

$Python = Join-Path $ProjectRoot "venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    Write-Host "Virtual environment not found: $Python" -ForegroundColor Red
    Write-Host "Create it with: py -3.11 -m venv venv"
    Write-Host "Install packages with: .\venv\Scripts\python.exe -m pip install -r requirements.txt"
    exit 1
}

$FrontendRoot = Join-Path $ProjectRoot "frontend-react"
if (-not (Test-Path (Join-Path $FrontendRoot "package.json"))) {
    Write-Host "frontend-react\package.json not found." -ForegroundColor Red
    exit 1
}

function Test-CrimoraUrl([string]$Url) {
    try {
        $null = Invoke-RestMethod -Uri $Url -TimeoutSec 3
        return $true
    } catch {
        return $false
    }
}

if (-not (Test-CrimoraUrl "http://127.0.0.1:8000/health")) {
    $BackendCommand = "Set-Location '$ProjectRoot'; & '$Python' -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
    Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $BackendCommand
    Write-Host "Backend terminal started." -ForegroundColor Yellow

    $BackendReady = $false
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 1
        if (Test-CrimoraUrl "http://127.0.0.1:8000/health") {
            $BackendReady = $true
            break
        }
    }

    if (-not $BackendReady) {
        Write-Host "Backend did not become ready. Read the red error in the backend terminal." -ForegroundColor Red
        exit 1
    }
}
Write-Host "Backend ready: http://127.0.0.1:8000" -ForegroundColor Green

try {
    Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 2 | Out-Null
    Write-Host "Ollama ready: http://127.0.0.1:11434" -ForegroundColor Green
} catch {
    if (Get-Command ollama -ErrorAction SilentlyContinue) {
        Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Minimized
        Write-Host "Ollama service started. AI may need a few seconds." -ForegroundColor Yellow
    } else {
        Write-Host "Ollama was not found in PATH. Analytics still works; generative AI requires Ollama." -ForegroundColor Yellow
    }
}

if (-not (Test-Path (Join-Path $FrontendRoot "node_modules"))) {
    Write-Host "Installing frontend packages..." -ForegroundColor Yellow
    Push-Location $FrontendRoot
    npm install
    Pop-Location
}

$FrontendCommand = "Set-Location '$FrontendRoot'; npm run dev"
Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $FrontendCommand
Write-Host "Frontend terminal started." -ForegroundColor Yellow

$FrontendReady = $false
for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    try {
        $response = Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:5173" -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            $FrontendReady = $true
            break
        }
    } catch {}
}

if (-not $FrontendReady) {
    Write-Host "Frontend did not become ready. Read the error in the frontend terminal." -ForegroundColor Red
    exit 1
}

Write-Host "Frontend ready: http://127.0.0.1:5173" -ForegroundColor Green
Write-Host "Swagger: http://127.0.0.1:8000/docs`n" -ForegroundColor Cyan
Start-Process "http://127.0.0.1:5173"
