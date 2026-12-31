"""SQLite connections and one-time installation on empty databases."""

import sqlite3
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


def connect(database):
    db = sqlite3.connect(database)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        if db.execute("PRAGMA foreign_keys").fetchone() != (1,):
            raise RuntimeError("SQLite foreign key enforcement unavailable")
        return db
    except BaseException:
        db.close()
        raise


def install_empty(db):
    """Apply both scripts in one transaction without committing caller work."""
    if db.in_transaction or db.execute("PRAGMA foreign_keys").fetchone() != (1,):
        raise RuntimeError("Expected idle connection with foreign keys enabled")
    if db.execute("SELECT 1 FROM sqlite_schema LIMIT 1").fetchone():
        raise RuntimeError("Expected an empty database")
    schema = (MIGRATIONS / "001_foundation.sql").read_text(encoding="utf-8")
    guards = (MIGRATIONS / "sqlite/001_guards.sql").read_text(encoding="utf-8")
    try:
        db.executescript(schema + "\n" + guards)
        if db.in_transaction:
            raise RuntimeError("Incomplete migration")
    except BaseException:
        db.rollback()
        raise
