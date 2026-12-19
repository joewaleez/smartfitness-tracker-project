"""Repository gateway and singleton connection manager for SQLite persistence."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from threading import RLock

class DatabaseManager:
    """Singleton manager centralizing SQLite connection creation."""
    _instance = None
    _lock = RLock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
            return cls._instance

    @contextmanager
    def connect(self, database_path):
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

class SQLiteRepository:
    """Shared repository boundary used by model services for transactional SQL access."""
    def __init__(self, manager=None):
        self.manager = manager or DatabaseManager()

    def session(self, database_path):
        return self.manager.connect(database_path)

_repository = SQLiteRepository()

def get_db(database_path):
    """Compatibility-friendly repository session used by all model services."""
    return _repository.session(database_path)
