
from pathlib import Path
from contextlib import contextmanager
import sqlite3

DB_FILE = Path(__file__).parent / "data" / "vergil.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            TEXT PRIMARY KEY,
    display_name  TEXT NOT NULL,
    email         TEXT,
    address_as    TEXT NOT NULL,
    default_location   TEXT,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    access_level   CHECK (access_level IN ('user', 'admin', 'guest')) DEFAULT 'guest' NOT NULL
);
CREATE TABLE IF NOT EXISTS user_aliases (

    alias            TEXT PRIMARY KEY COLLATE NOCASE,
    user_id          TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE
);
""" 

@contextmanager
def get_connection():

    DB_FILE.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)