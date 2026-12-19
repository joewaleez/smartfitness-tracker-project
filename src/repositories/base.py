import sqlite3
from src.database.manager import DatabaseManager


class DuplicateRecordError(Exception):
    """Raised when a UNIQUE constraint is violated (for example a registered email)."""


class BaseRepository:
    """Gives each repository access to the singleton connection manager for one database file."""

    def __init__(self, path):
        self.path = path

    def _db(self):
        return DatabaseManager.instance().connection(self.path)

    @staticmethod
    def _rows(cursor):
        return [dict(r) for r in cursor]

    @staticmethod
    def _one(row):
        return dict(row) if row else None


IntegrityError = sqlite3.IntegrityError
