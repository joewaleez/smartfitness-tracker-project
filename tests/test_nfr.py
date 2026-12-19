from contextlib import closing
# Non-functional requirement verification (NFR-01, NFR-02, NFR-04, NFR-05). See docs/FinalReport for the test protocol.
import sqlite3
import time
from src.models import meal


def test_nfr01_daily_summary_loads_within_two_seconds(logged_in_client, app):
    # NFR-01: 20 measured page loads on a 90-day dataset; pass if at least 19 are <= 2 seconds
    db = app.config['DATABASE']
    from datetime import date, timedelta
    start = date(2026, 9, 1)
    for i in range(90):
        meal.create_meal(db, 1, (start + timedelta(days=i)).isoformat(), 'lunch', [(6, 1), (2, 1), (12, 2)])
    timings = []
    for _ in range(20):
        t0 = time.perf_counter()
        r = logged_in_client.get('/nutrition?date=2026-09-15')
        timings.append(time.perf_counter() - t0)
        assert r.status_code == 200
    within = sum(1 for t in timings if t <= 2.0)
    assert within >= 19, f"only {within}/20 loads were within 2 s (max {max(timings):.3f}s)"


def test_nfr02_passwords_are_hashed(logged_in_client, app):
    # NFR-02: no plaintext password in the database and a salted hashing function is used
    with closing(sqlite3.connect(app.config['DATABASE'])) as c:
        stored = c.execute("SELECT password_hash FROM users").fetchone()[0]
    assert 'password123' not in stored
    assert stored.startswith(('scrypt:', 'pbkdf2:'))


def test_nfr02_users_cannot_access_each_others_records(client, app):
    # NFR-02: user B cannot read or modify user A's meal, workout, or weight records
    client.post('/register', data={'name': 'Owner', 'email': 'owner@example.com', 'password': 'password123'})
    client.post('/workouts', data={'workout_date': '2026-12-01', 'workout_type': 'Swim', 'duration_min': '40'})
    client.post('/nutrition', data={'meal_date': '2026-12-01', 'meal_type': 'lunch', 'food_id': ['12'], 'quantity': ['1']})
    client.post('/weight', data={'record_date': '2026-12-01', 'weight_kg': '70'})
    client.post('/logout')
    client.post('/register', data={'name': 'Intruder', 'email': 'intruder@example.com', 'password': 'password123'})
    with closing(sqlite3.connect(app.config['DATABASE'])) as c:
        meal_id = c.execute("SELECT meal_id FROM meals").fetchone()[0]
    assert client.get(f'/nutrition/{meal_id}').status_code == 404
    assert client.get('/workouts/1/edit').status_code == 404
    assert client.post('/workouts/1/delete').status_code == 404
    assert client.post(f'/nutrition/{meal_id}/delete').status_code == 404
    assert b'70.0 kg' not in client.get('/weight').data
    with closing(sqlite3.connect(app.config['DATABASE'])) as c:
        assert c.execute("SELECT COUNT(*) FROM workouts").fetchone()[0] == 1
        assert c.execute("SELECT COUNT(*) FROM meals").fetchone()[0] == 1


def test_nfr04_invalid_records_are_never_persisted(logged_in_client, app):
    # NFR-04: missing fields, negative durations, invalid quantities and non-positive weights are rejected
    db = app.config['DATABASE']
    logged_in_client.post('/workouts', data={'workout_date': '2026-12-01', 'workout_type': 'Run', 'duration_min': '-5'})
    logged_in_client.post('/weight', data={'record_date': '2026-12-01', 'weight_kg': '0'})
    logged_in_client.post('/sleep', data={'sleep_date': '2026-12-01', 'bedtime': 'bad', 'wake_up_time': '07:00'})
    logged_in_client.post('/nutrition', data={'meal_date': '', 'meal_type': 'lunch', 'food_id': ['12'], 'quantity': ['1']})
    with closing(sqlite3.connect(db)) as c:
        for table in ('workouts', 'weight_records', 'sleep_records', 'meals', 'meal_items'):
            assert c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0, table


def test_nfr05_responsive_layout_hooks_present(client):
    # NFR-05 (automated part): viewport meta tag present and a mobile breakpoint defined.
    # Full cross-browser checks are manual and are recorded in the Final Report.
    html = client.get('/login').data
    assert b'name="viewport"' in html and b'width=device-width' in html
    with open('src/static/style.css', encoding='utf-8') as f:
        assert '@media (max-width: 640px)' in f.read()
