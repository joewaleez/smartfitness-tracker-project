from datetime import date

def register(client):
    response = client.post("/register", data={
        "name": "Bonus Tester", "email": "bonus@example.com", "password": "password123"
    })
    assert response.status_code == 302


def test_csv_export_is_authenticated_and_downloadable(client):
    response = client.get("/export/data.csv")
    assert response.status_code in (302, 401)
    register(client)
    response = client.get("/export/data.csv")
    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert b"Profile" in response.data and b"Workouts" in response.data

def test_weekly_summary_page(client):
    register(client)
    response = client.get("/weekly-summary")
    assert response.status_code == 200
    assert b"Weekly Activity Summary" in response.data
    assert b"Workout sessions" in response.data

def test_weekly_summary_aggregates_real_records(client):
    register(client)
    today = date.today().isoformat()
    with client.session_transaction() as sess:
        uid = sess["user_id"]
    with client.application.app_context():
        from flask import current_app
        from src.repositories.schema_repository import get_db
        from src.repositories.workout_domain_repository import add_workout, add_exercise
        from src.repositories.health_repository import add_water, add_sleep
        from src.repositories.meal_repository import foods, create_meal
        path = current_app.config["DATABASE"]
        workout_id = add_workout(path, uid, today, "Strength", "45", "")
        add_exercise(path, uid, workout_id, "Squat", "3", "8", "", "50")
        food = foods(path)[0]
        create_meal(path, uid, today, "breakfast", [(food["food_id"], 1)])
        add_water(path, uid, today, 500)
        add_sleep(path, uid, today, "23:00", "07:00")
    response = client.get("/weekly-summary")
    assert response.status_code == 200
    assert b"Workout sessions" in response.data
    assert b"45" in response.data
    assert b"500" in response.data
    assert b"8.0" in response.data


def test_csv_adapter_neutralizes_spreadsheet_formulas():
    from src.adapters.csv_export_adapter import CsvExportAdapter
    response = CsvExportAdapter().response("test.csv", [("User input", [{"value": "=2+2"}])])
    assert response.mimetype == "text/csv"
    assert "'=2+2" in response.get_data(as_text=True)
