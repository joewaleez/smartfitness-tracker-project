"""Environment-specific Flask settings used by the application factory."""
import os
from pathlib import Path

class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-development-key")
    DATABASE = os.environ.get("DATABASE_PATH", str(Path("instance") / "health_tracker.db"))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

class DevelopmentConfig(BaseConfig):
    DEBUG = True

class TestingConfig(BaseConfig):
    TESTING = True
    DATABASE = os.environ.get("TEST_DATABASE_PATH", str(Path("instance") / "testing.db"))
    WTF_CSRF_ENABLED = False

class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True

CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
