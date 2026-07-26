# Add this code to backend/main.py

from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Keep your existing FastAPI app creation:
# app = FastAPI(...)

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
