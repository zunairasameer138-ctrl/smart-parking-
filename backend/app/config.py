"""Paths and constants. Loads .env/.env.local; DATABASE_URL uses Neon Postgres, PARKING_DB uses local SQLite."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

if not os.getenv("PARKING_DB"):
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env", override=False)
        load_dotenv(ROOT / ".env.local", override=False)
    except ImportError:
        pass

DATABASE_URL = (os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL") or "").strip()
DATABASE_URL_UNPOOLED = (
    os.getenv("DATABASE_URL_UNPOOLED")
    or os.getenv("POSTGRES_URL_NON_POOLING")
    or DATABASE_URL
).strip()
DB_PATH = Path(os.getenv("PARKING_DB", ROOT / "parking.db"))
EXPORTS = ROOT / "exports"
