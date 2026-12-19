"""Application factory (Bonus 1B): create_app(config_name) builds an isolated Flask app per call."""
import os
from flask import Flask
from src.config import CONFIG_MAP
from src.database.manager import DatabaseManager


def create_app(config_name=None, test_config=None):
    # Backwards compatible with create_app({...overrides...}), which means "testing configuration".
    if isinstance(config_name, dict):
        test_config, config_name = config_name, "testing"
    name = config_name or os.environ.get("FLASK_CONFIG", "development")
    if name not in CONFIG_MAP:
        raise ValueError(f"Unknown configuration '{name}'. Use one of: {', '.join(CONFIG_MAP)}")
    cfg = CONFIG_MAP[name]

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(cfg)
    if not app.config.get("DATABASE"):
        env_path = os.environ.get("DATABASE_PATH") if cfg.USE_ENV_DATABASE else None
        app.config["DATABASE"] = env_path or os.path.join(app.instance_path, cfg.DB_FILENAME)
    if test_config:
        app.config.update(test_config)
    app.config["MAIL_OUTBOX"] = []
    app.config["CONFIG_NAME"] = name
    cfg.init_app(app)

    os.makedirs(app.instance_path, exist_ok=True)
    DatabaseManager.instance().init_schema(app.config["DATABASE"])

    from src.controllers import register_blueprints
    register_blueprints(app)
    return app
