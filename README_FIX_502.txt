CRIMORA AI — 502 AND NARROW-LAYOUT FIX

Why status 502 appeared:
The React development server was running, but FastAPI was not reachable on 127.0.0.1:8000. Vite returned 502 for API calls.

Recommended startup:
1. Double-click START_CRIMORA_FIXED.bat from the project root.
2. Wait until it says Backend ready and Frontend ready.
3. Open http://127.0.0.1:5173.

Manual startup:
Backend terminal (from project root):
  .\venv\Scripts\Activate.ps1
  python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

Frontend terminal:
  cd frontend-react
  npm run dev

Checks:
  http://127.0.0.1:8000/health
  http://127.0.0.1:8000/api/analytics/summary
  http://127.0.0.1:8000/docs
  http://127.0.0.1:5173

This fix does not replace or retrain the ML model. It does not change the Ollama generative-AI services or model files.
