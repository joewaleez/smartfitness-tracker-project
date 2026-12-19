"""Environment configurations used by the application factory (Bonus 1B).

create_app("development" | "testing" | "production") copies one of these classes into app.config, so each
environment has its own settings and its own database file without any global state.
"""
import os

DEFAULT_SECRET = "change-this-development-key"


class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", DEFAULT_SECRET)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    TESTING = False
    DEBUG = False
    DATABASE = None              # resolved by the factory when left empty
    DB_FILENAME = "health_tracker.db"
    USE_ENV_DATABASE = True      # honour the DATABASE_PATH environment variable

    @classmethod
    def init_app(cls, app):
        """Hook for environment-specific checks."""


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    DB_FILENAME = "dev_health_tracker.db"


class TestingConfig(BaseConfig):
    TESTING = True
    SECRET_KEY = "test-secret-key"
    DB_FILENAME = "test_health_tracker.db"   # isolated test database
    USE_ENV_DATABASE = False


class ProductionConfig(BaseConfig):
    @classmethod
    def init_app(cls, app):
        if app.config["SECRET_KEY"] == DEFAULT_SECRET:
            raise RuntimeError("Set a real SECRET_KEY environment variable before running in production.")


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
