import os
from flask import Flask
from src.models.database import init_db
from src.controllers.auth_controller import auth_bp
from src.controllers.account_controller import account_bp
from src.controllers.workout_controller import workout_bp
from src.controllers.health_controller import health_bp
from src.controllers.dashboard_controller import dashboard_bp

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "change-this-development-key"),
        DATABASE=os.environ.get("DATABASE_PATH", os.path.join(app.instance_path, "health_tracker.db")),
    )
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    init_db(app.config["DATABASE"])
    app.register_blueprint(auth_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(workout_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(dashboard_bp)
    return app
