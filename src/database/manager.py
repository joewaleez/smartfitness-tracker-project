"""Singleton database connection manager (Bonus 1D: Singleton pattern).

Every repository obtains its connections from the one DatabaseManager instance, so connection handling
(foreign keys, row factory, commit/rollback/close) and schema initialisation live in exactly one place.
"""
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path

from src.database.schema import SCHEMA, seed_food_items


class DatabaseManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                inst = super().__new__(cls)
                inst._initialised = set()
                cls._instance = inst
            return cls._instance

    @classmethod
    def instance(cls):
        return cls()

    @classmethod
    def reset(cls):
        """Drop the shared instance (used by tests that need a clean manager)."""
        with cls._lock:
            cls._instance = None

    @contextmanager
    def connection(self, path):
        """Yield a connection; commit on success, roll back on error, always close."""
        conn = sqlite3.connect(str(path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_schema(self, path):
        """Create tables and seed the food catalogue (idempotent)."""
        path = str(path)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connection(path) as db:
            db.executescript(SCHEMA)
            seed_food_items(db)
        self._initialised.add(path)

    def is_initialised(self, path):
        return str(path) in self._initialised
