import os
from flask import Flask
from src.config import CONFIGS
from src.models.database import init_db
from src.controllers.auth_controller import auth_bp
from src.controllers.account_controller import account_bp
from src.controllers.workout_controller import workout_bp
from src.controllers.health_controller import health_bp
from src.controllers.dashboard_controller import dashboard_bp
from src.controllers.nutrition_controller import nutrition_bp
from src.controllers.progress_controller import progress_bp
from src.controllers.routine_controller import routine_bp
from src.controllers.export_controller import export_bp
from src.controllers.insights_controller import insights_bp


def create_app(config_name="development", test_config=None):
    """Application Factory: create an isolated Flask app for each configuration."""
    if isinstance(config_name, dict) and test_config is None:
        test_config, config_name = config_name, "testing"
    app = Flask(__name__, instance_relative_config=True)
    selected = CONFIGS.get(config_name, CONFIGS["development"])
    app.config.from_object(selected)
    app.config["MAIL_OUTBOX"] = []
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    init_db(app.config["DATABASE"])
    for blueprint in (auth_bp, account_bp, workout_bp, health_bp, dashboard_bp,
                      nutrition_bp, progress_bp, routine_bp, export_bp, insights_bp):
        app.register_blueprint(blueprint)
    return app
