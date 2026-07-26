# Crimora AI Frontend

This frontend is already wired to the FastAPI endpoints created in the Crimora AI backend.

## Folder placement

Copy the complete `frontend` folder into the project root:

```text
crimora-ai/
├── backend/
├── data/
├── models/
├── reports/
└── frontend/
    ├── index.html
    ├── styles.css
    └── app.js
```

## FastAPI integration

Add these imports to `backend/main.py`:

```python
from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
```

After creating `app = FastAPI(...)`, add:

```python
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/frontend",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="frontend",
)


@app.get("/", include_in_schema=False)
def frontend_home():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )
```

Keep all existing `app.include_router(...)` lines.

Start the backend:

```powershell
python -m uvicorn backend.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/
```

Swagger remains available at:

```text
http://127.0.0.1:8000/docs
```

## Endpoints used by the frontend

- `GET /api/chat/health`
- `POST /api/chat/ask`
- `GET /api/analytics/summary`
- `GET /api/investigation/fir/{fir_number}`
- `GET /api/risk-alerts/fir/{fir_number}`
- `GET /api/network/fir/{fir_number}`
- `GET /api/reports/investigation/{fir_number}`
- `GET /api/forecast/districts`
- `GET /api/forecast/district`

The frontend uses relative URLs, so it works without CORS when served from the same FastAPI application.

## Test FIR

```text
IND-CRIME-0000103
```

## Important

Actual CCTV video files and vehicle images must exist at the paths stored in the database before they can be played or displayed. The current frontend displays CCTV metadata and evidence paths.
