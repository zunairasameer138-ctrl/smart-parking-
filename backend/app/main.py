"""Entry point: connects routers and serves the frontend."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .database import init_db
from .routers import vehicles, slots, reports, settings

init_db()
app = FastAPI(title="Smart Parking")
for r in (vehicles, slots, reports, settings): app.include_router(r.router)

@app.get("/api/health")
def health(): return {"status": "ok"}

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
