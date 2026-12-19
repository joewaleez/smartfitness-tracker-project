from datetime import date

def register(client):
    response = client.post("/register", data={
        "name": "Bonus Tester", "email": "bonus@example.com", "password": "password123"
    })
    assert response.status_code == 302

from src.models.user import User

def test_create_routine_and_start_workout(client):
    register(client)
    response = client.post("/routines", data={
        "routine_name": "Upper Body", "description": "Push and pull",
        "exercise_name": ["Bench Press", "Row", ""],
        "sets": ["3", "3", ""], "repetitions": ["10", "12", ""],
        "distance_km": ["", "", ""], "load_kg": ["40", "30", ""],
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Upper Body" in response.data

    with client.application.app_context():
        from flask import current_app
        from src.models.user import User
        user = User.authenticate(current_app.config["DATABASE"], "bonus@example.com", "password123")
        uid = user["user_id"]
    from src.models.routine import list_routines
    routines = list_routines(client.application.config["DATABASE"], uid)
    assert len(routines) == 1
    response = client.post(f"/routines/{routines[0]['routine_id']}/start",
                           data={"workout_date": date.today().isoformat(), "duration_min": "45"},
                           follow_redirects=True)
    assert response.status_code == 200
    assert b"Bench Press" in response.data

def test_routine_requires_exercise(client):
    register(client)
    response = client.post("/routines", data={"routine_name": "Empty", "exercise_name": [""]},
                           follow_redirects=True)
    assert b"Add at least one exercise" in response.data

def test_personal_records_page_empty_state(client):
    register(client)
    response = client.get("/personal-records")
    assert response.status_code == 200
    assert b"No exercise data yet" in response.data

def test_personal_records_calculated_for_logged_in_user(client):
    register(client)
    client.post("/workouts", data={"workout_date": date.today().isoformat(),
        "workout_type": "Strength", "duration_min": "40", "notes": ""})
    with client.session_transaction() as sess:
        uid = sess["user_id"]
    with client.application.app_context():
        from flask import current_app
        from src.models.workout import list_workouts, add_exercise
        path = current_app.config["DATABASE"]
        workout = list_workouts(path, uid)[0]
        add_exercise(path, uid, workout["workout_id"], "Deadlift", "3", "5", "", "100")
        add_exercise(path, uid, workout["workout_id"], "Deadlift", "2", "3", "", "120")
    response = client.get("/personal-records")
    assert b"Deadlift" in response.data
    assert b"120.0" in response.data

def test_user_cannot_start_another_users_routine(client):
    register(client)
    client.post("/routines", data={
        "routine_name": "Private Routine",
        "exercise_name": ["Push Up"],
        "sets": ["3"], "repetitions": ["10"],
        "distance_km": [""], "load_kg": [""],
    })
    from src.repositories.routine_service_repository import list_routines
    with client.session_transaction() as sess:
        owner_id = sess["user_id"]
    routine_id = list_routines(client.application.config["DATABASE"], owner_id)[0]["routine_id"]
    client.post("/logout")
    client.post("/register", data={
        "name": "Other User", "email": "other@example.com", "password": "password123"
    })
    response = client.post(f"/routines/{routine_id}/start",
        data={"workout_date": date.today().isoformat(), "duration_min": "30"},
        follow_redirects=True)
    assert b"Routine not found" in response.data
