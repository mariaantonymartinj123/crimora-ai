$ErrorActionPreference = "Continue"
Write-Host "Checking Crimora services..." -ForegroundColor Cyan

function Check-Url($Name, $Url) {
  try {
    $response = Invoke-WebRequest -UseBasicParsing $Url -TimeoutSec 5
    Write-Host "[OK] $Name - $Url ($($response.StatusCode))" -ForegroundColor Green
  } catch {
    Write-Host "[OFFLINE] $Name - $Url" -ForegroundColor Red
  }
}

Check-Url "FastAPI health" "http://127.0.0.1:8000/health"
Check-Url "FastAPI docs" "http://127.0.0.1:8000/docs"
Check-Url "React frontend" "http://127.0.0.1:5173"
Check-Url "Ollama" "http://127.0.0.1:11434/api/tags"
