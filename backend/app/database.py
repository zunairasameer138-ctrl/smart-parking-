"""Database connection (Neon Lakebase Postgres via DATABASE_URL, or SQLite locally), 6 tables, and starter data."""
import os
import sqlite3
from .config import DATABASE_URL, DATABASE_URL_UNPOOLED, DB_PATH

SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS admin(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS vehicles(id INTEGER PRIMARY KEY, reg_no TEXT UNIQUE NOT NULL, owner TEXT NOT NULL,
  contact TEXT NOT NULL, vtype TEXT NOT NULL CHECK(vtype IN ('Car','Bike','Van')));
CREATE TABLE IF NOT EXISTS parking_slots(id INTEGER PRIMARY KEY, slot_no TEXT UNIQUE NOT NULL,
  vtype TEXT NOT NULL CHECK(vtype IN ('Car','Bike','Van')),
  status TEXT NOT NULL DEFAULT 'available' CHECK(status IN ('available','occupied','maintenance')));
CREATE TABLE IF NOT EXISTS parking_rates(vtype TEXT PRIMARY KEY, first_hour INTEGER NOT NULL, extra_hour INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS parking_records(id INTEGER PRIMARY KEY, ticket_id TEXT UNIQUE NOT NULL,
  vehicle_id INTEGER NOT NULL REFERENCES vehicles(id), slot_id INTEGER NOT NULL REFERENCES parking_slots(id),
  entry_time TEXT NOT NULL, exit_time TEXT);
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY, record_id INTEGER NOT NULL REFERENCES parking_records(id),
  amount INTEGER NOT NULL, method TEXT NOT NULL CHECK(method IN ('Cash','Card')), paid_at TEXT NOT NULL);
"""

PG_SCHEMA = """
CREATE TABLE IF NOT EXISTS admin(id SERIAL PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS vehicles(id SERIAL PRIMARY KEY, reg_no TEXT UNIQUE NOT NULL, owner TEXT NOT NULL,
  contact TEXT NOT NULL, vtype TEXT NOT NULL CHECK(vtype IN ('Car','Bike','Van')));
CREATE TABLE IF NOT EXISTS parking_slots(id SERIAL PRIMARY KEY, slot_no TEXT UNIQUE NOT NULL,
  vtype TEXT NOT NULL CHECK(vtype IN ('Car','Bike','Van')),
  status TEXT NOT NULL DEFAULT 'available' CHECK(status IN ('available','occupied','maintenance')));
CREATE TABLE IF NOT EXISTS parking_rates(vtype TEXT PRIMARY KEY, first_hour INTEGER NOT NULL, extra_hour INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS parking_records(id SERIAL PRIMARY KEY, ticket_id TEXT UNIQUE NOT NULL,
  vehicle_id INTEGER NOT NULL REFERENCES vehicles(id), slot_id INTEGER NOT NULL REFERENCES parking_slots(id),
  entry_time TEXT NOT NULL, exit_time TEXT);
CREATE TABLE IF NOT EXISTS payments(id SERIAL PRIMARY KEY, record_id INTEGER NOT NULL REFERENCES parking_records(id),
  amount INTEGER NOT NULL, method TEXT NOT NULL CHECK(method IN ('Cash','Card')), paid_at TEXT NOT NULL);
"""


class _PgRow:
    """Row wrapper matching sqlite3.Row indexing by column name, position, keys(), iter(), and dict()."""

    def __init__(self, columns, values):
        self._cols = tuple(columns)
        self._vals = tuple(values)
        self._map = dict(zip(self._cols, self._vals))

    def __getitem__(self, key):
        return self._vals[key] if isinstance(key, int) else self._map[key]

    def keys(self):
        return self._cols

    def __iter__(self):
        return iter(self._vals)

    def __len__(self):
        return len(self._vals)


class _PgCursor:
    """Cursor wrapper returning _PgRow instances compatible with sqlite3.Row usage."""

    def __init__(self, cur):
        self._cur = cur
        self._cols = [d.name for d in cur.description] if cur.description else []

    def fetchone(self):
        row = self._cur.fetchone()
        return _PgRow(self._cols, row) if row is not None else None

    def fetchall(self):
        return [_PgRow(self._cols, row) for row in self._cur.fetchall()]

    def __iter__(self):
        return iter(self.fetchall())


class _PgConn:
    """PostgreSQL connection wrapper translating '?' placeholders to '%s' and safe for PgBouncer pooling."""

    def __init__(self, url: str):
        import psycopg
        self._con = psycopg.connect(url, prepare_threshold=None, connect_timeout=10)
        self._closed = False

    def execute(self, sql: str, params=()):
        cur = self._con.cursor()
        cur.execute(sql.replace("?", "%s"), tuple(params))
        return _PgCursor(cur)

    def executemany(self, sql: str, seq):
        cur = self._con.cursor()
        cur.executemany(sql.replace("?", "%s"), [tuple(p) for p in seq])
        return cur

    def commit(self):
        self._con.commit()

    def close(self):
        if not self._closed:
            self._closed = True
            self._con.close()

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass


_INITIALIZED = False


def connect(path=DB_PATH):
    if DATABASE_URL:
        return _PgConn(DATABASE_URL)
    if os.getenv("VERCEL") and not os.getenv("PARKING_DB"):
        raise RuntimeError("DATABASE_URL is not set in Vercel Environment Variables.")
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db(path=DB_PATH):
    global _INITIALIZED
    # Use direct (unpooled) connection for schema DDL per Neon best practices.
    con = _PgConn(DATABASE_URL_UNPOOLED) if DATABASE_URL_UNPOOLED else connect(path)
    try:
        if DATABASE_URL_UNPOOLED:
            for stmt in PG_SCHEMA.strip().split(";"):
                if stmt.strip():
                    con.execute(stmt)
        else:
            con.executescript(SQLITE_SCHEMA)
        if not con.execute("SELECT 1 FROM parking_rates LIMIT 1").fetchone():
            con.executemany("INSERT INTO parking_rates VALUES(?,?,?) ON CONFLICT DO NOTHING", [("Bike", 30, 20), ("Car", 60, 40), ("Van", 100, 60)])
            slots = [(f"C{i}", "Car") for i in range(1, 9)] + [(f"B{i}", "Bike") for i in range(1, 5)] + [(f"V{i}", "Van") for i in range(1, 3)]
            con.executemany("INSERT INTO parking_slots(slot_no,vtype) VALUES(?,?) ON CONFLICT DO NOTHING", slots)
            con.execute("INSERT INTO admin(username,password) VALUES('admin','admin123') ON CONFLICT DO NOTHING")  # demo only: v2 = hashed + login screen
        con.commit()
        _INITIALIZED = True
    finally:
        con.close()


def ensure_db():
    if not _INITIALIZED:
        init_db()
