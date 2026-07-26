# Crimora AI — Correctly Linked Full Project

This package keeps the existing datasets, trained ML pipeline, Ollama service, chat router and analytical services. The integration changes are limited to application startup, database path resolution, CORS, React API configuration, static React serving, and the dashboard shell-width CSS defect.

## First-time installation

Open PowerShell in this project folder:

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cd frontend-react
npm install
cd ..
```

Python 3.11 is recommended for the ML stack. Do not recreate or retrain the model: the trained pipeline is already in `models/crime_forecast/`.

## Start everything

Double-click `START_CRIMORA.bat`, or run:

```powershell
.\start_crimora.ps1
```

Addresses:

- React: `http://127.0.0.1:5173`
- FastAPI: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`
- Ollama: `http://127.0.0.1:11434`

## Manual startup

Backend from the project root:

```powershell
.\venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend in another terminal:

```powershell
cd frontend-react
npm run dev
```

Never run `npm` inside `frontend/`; that is the legacy static HTML backup and has no React `package.json`.

## Production-style single server

After you build the React app, FastAPI serves `frontend-react/dist/` at `http://127.0.0.1:8000`. Build it with:

```powershell
cd frontend-react
npm run build
cd ..
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

## Connection check

```powershell
powershell -ExecutionPolicy Bypass -File .\CHECK_CONNECTION.ps1
```

## Preserved systems

- `models/crime_forecast/ncrb_crime_forecast_pipeline.pkl` — unchanged
- `backend/services/crime_forecast_service.py` — unchanged
- `backend/services/ollama_service.py` — unchanged
- `backend/routers/chat.py` — unchanged
- all data files and `data/crimora.db` — unchanged
