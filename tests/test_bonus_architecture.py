from datetime import date
from src.repositories.database_repository import DatabaseManager
from src.services.calorie_strategy import strategy_for

def test_singleton_database_manager():
    assert DatabaseManager() is DatabaseManager()

def test_calorie_strategy_below_at_above():
    assert strategy_for(1500, 2000).classify(1500, 2000) == "below"
    assert strategy_for(2000, 2000).classify(2000, 2000) == "at"
    assert strategy_for(2200, 2000).classify(2200, 2000) == "above"


def test_application_factory_loads_testing_configuration(tmp_path):
    from src import create_app
    app = create_app("testing", {"DATABASE": str(tmp_path / "factory-test.db")})
    assert app.config["TESTING"] is True
    assert "routine" in app.blueprints
    assert "export" in app.blueprints
    assert "insights" in app.blueprints
