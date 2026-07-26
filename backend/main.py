from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.database import Base, engine
from backend.models import Crime  # noqa: F401 - registers SQLAlchemy models

from backend.routers.analytics import router as analytics_router
from backend.routers.behavioral_profile import router as behavioral_profile_router
from backend.routers.cdr import router as cdr_router
from backend.routers.chat import router as chat_router
from backend.routers.cctv import router as cctv_router
from backend.routers.crime_forecast import router as crime_forecast_router
from backend.routers.crimes import router as crimes_router
from backend.routers.criminal_history import router as criminal_history_router
from backend.routers.forecast import router as forecast_router
from backend.routers.hotspots import router as hotspots_router
from backend.routers.investigation import router as investigation_router
from backend.routers.investigation_reports import router as investigation_reports_router
from backend.routers.network import router as network_router
from backend.routers.network_analysis import router as network_analysis_router
from backend.routers.reports import router as reports_router
from backend.routers.risk_alerts import router as risk_alerts_router
from backend.routers.timeline import router as timeline_router
from backend.routers.transactions import router as transactions_router
from backend.routers.vehicles import router as vehicles_router
from backend.routers.victims import router as victims_router


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REACT_DIR = PROJECT_ROOT / "frontend-react"
REACT_DIST_DIR = REACT_DIR / "dist"
LEGACY_FRONTEND_DIR = PROJECT_ROOT / "frontend"

# Create database tables without changing the existing database or ML assets.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Crimora AI",
    description="Intelligent Conversational AI and Crime Analytics Platform",
    version="1.0.0",
)

# React development server uses port 5173. CORS also permits the Vite preview port.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:4173",
        "http://localhost:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routers. The ML forecasting and Ollama/chat services remain unchanged.
app.include_router(crimes_router)
app.include_router(chat_router)
app.include_router(analytics_router)
app.include_router(hotspots_router)
app.include_router(network_router)
app.include_router(forecast_router)
app.include_router(reports_router)
app.include_router(criminal_history_router)
app.include_router(victims_router)
app.include_router(timeline_router)
app.include_router(vehicles_router)
app.include_router(cctv_router)
app.include_router(transactions_router)
app.include_router(cdr_router)
app.include_router(investigation_router)
app.include_router(network_analysis_router)
app.include_router(behavioral_profile_router)
app.include_router(risk_alerts_router)
app.include_router(investigation_reports_router)
app.include_router(crime_forecast_router)


@app.get("/health", tags=["System"])
def health_check():
    return {
        "project": "Crimora AI",
        "status": "healthy",
        "database": "connected",
        "frontend": "built" if (REACT_DIST_DIR / "index.html").exists() else "development",
        "ai_service": "configured",
        "analytics_service": "available",
        "hotspot_service": "available",
        "network_service": "available",
        "forecast_service": "available",
        "documentation": "/docs",
    }


# Production React assets. Run `npm run build` in frontend-react to refresh dist/.
if (REACT_DIST_DIR / "assets").exists():
    app.mount(
        "/assets",
        StaticFiles(directory=str(REACT_DIST_DIR / "assets")),
        name="react-assets",
    )

# Keep the old HTML frontend available only as a backup reference.
if LEGACY_FRONTEND_DIR.exists():
    app.mount(
        "/legacy",
        StaticFiles(directory=str(LEGACY_FRONTEND_DIR), html=True),
        name="legacy-frontend",
    )


def react_index() -> FileResponse:
    index_file = REACT_DIST_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(
            status_code=503,
            detail=(
                "React build not found. For development run `npm run dev` in "
                "frontend-react, or run `npm run build` before serving from FastAPI."
            ),
        )
    return FileResponse(index_file)


@app.get("/", include_in_schema=False)
def frontend_home():
    return react_index()


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_spa_fallback(full_path: str):
    # Never turn an unknown API request into an HTML page.
    protected_prefixes = ("api/", "docs", "redoc", "openapi.json", "health")
    if full_path.startswith(protected_prefixes):
        raise HTTPException(status_code=404, detail="Route not found.")

    requested_file = REACT_DIST_DIR / full_path
    try:
        requested_file.resolve().relative_to(REACT_DIST_DIR.resolve())
    except ValueError as error:
        raise HTTPException(status_code=404, detail="File not found.") from error

    if requested_file.is_file():
        return FileResponse(requested_file)

    return react_index()
