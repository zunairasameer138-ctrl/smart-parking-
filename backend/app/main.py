"""Entry point: connects routers and serves the frontend."""
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .config import DATABASE_URL
from .database import ensure_db, init_db
from .routers import vehicles, slots, reports, settings

try:
    init_db()
except Exception:
    # Avoid crashing serverless cold-start import; requests surface the error via JSON.
    pass

app = FastAPI(title="Smart Parking")


@app.middleware("http")
async def _ensure_db_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/") and request.url.path != "/api/health":
        try:
            ensure_db()
        except Exception as exc:
            return JSONResponse(status_code=500, content={"detail": f"Database error: {exc}"})
    return await call_next(request)


for r in (vehicles, slots, reports, settings):
    app.include_router(r.router)


@app.get("/api/health")
def health():
    try:
        ensure_db()
        return {"status": "ok", "db": "postgres" if DATABASE_URL else "sqlite"}
    except Exception as exc:
        return JSONResponse(status_code=500, content={"status": "error", "detail": str(exc)})


FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
