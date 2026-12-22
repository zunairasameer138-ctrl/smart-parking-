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


def _clean_env(name: str) -> str:
    return os.getenv(name, "").strip().strip('"').strip("'")


DATABASE_URL = _clean_env("DATABASE_URL") or _clean_env("POSTGRES_URL")
DATABASE_URL_UNPOOLED = (
    _clean_env("DATABASE_URL_UNPOOLED")
    or _clean_env("POSTGRES_URL_NON_POOLING")
    or DATABASE_URL
)
DB_PATH = Path(os.getenv("PARKING_DB", ROOT / "parking.db"))
EXPORTS = ROOT / "exports"
