# Progress chart tests (FR-18) and workout frequency calculation
from datetime import date
from src.models import progress


def test_progress_empty_state_with_insufficient_data(logged_in_client):
    # FR-18 alternative flow: one data point must not produce a misleading chart
    logged_in_client.post('/weight', data={'record_date': '2026-12-01', 'weight_kg': '65'})
    r = logged_in_client.get('/progress?chart=weight&start=2026-11-01&end=2026-12-18')
    assert b'Not enough data yet' in r.data


def test_weight_chart_shows_labelled_values(logged_in_client):
    # FR-18 normal flow: labelled chart with units and the selected date range
    logged_in_client.post('/weight', data={'record_date': '2026-12-01', 'weight_kg': '65'})
    logged_in_client.post('/weight', data={'record_date': '2026-12-08', 'weight_kg': '66'})
    r = logged_in_client.get('/progress?chart=weight&start=2026-11-30&end=2026-12-10')
    assert b'65.0 kg' in r.data and b'66.0 kg' in r.data and b'Range 2026-11-30 to 2026-12-10' in r.data


def test_progress_rejects_reversed_range(logged_in_client):
    r = logged_in_client.get('/progress?chart=weight&start=2026-12-10&end=2026-12-01')
    assert b'cannot be before the start date' in r.data


def test_workout_frequency_groups_by_week(app):
    # Two workouts in the same Monday-based week count as 2; the empty week is included as 0
    db = app.config['DATABASE']
    from src.models.user import User
    from src.models import workout
    uid = User.register(db, 'Runner', 'runner@example.com', 'password123')
    workout.add_workout(db, uid, '2026-12-07', 'Run', 30, '')   # Monday
    workout.add_workout(db, uid, '2026-12-09', 'Yoga', 45, '')  # Wednesday, same week
    series = progress.workout_frequency(db, uid, date(2026, 12, 7), date(2026, 12, 20))
    assert series[0] == {'label': '2026-12-07', 'value': 2}
    assert series[1] == {'label': '2026-12-14', 'value': 0}


def test_calorie_and_workout_charts_render(logged_in_client):
    # FR-18: calories-vs-target and workout-frequency charts render with their units
    logged_in_client.post('/goals', data={'goal_type': 'daily_calories', 'target_value': '2000', 'start_date': '2026-12-01'})
    logged_in_client.post('/nutrition', data={'meal_date': '2026-12-02', 'meal_type': 'lunch',
                                              'food_id': ['6'], 'quantity': ['2']})
    logged_in_client.post('/nutrition', data={'meal_date': '2026-12-03', 'meal_type': 'lunch',
                                              'food_id': ['6'], 'quantity': ['1']})
    r = logged_in_client.get('/progress?chart=calories&start=2026-12-01&end=2026-12-04')
    assert b'330.0 kcal' in r.data and b'2000 target' in r.data
    logged_in_client.post('/workouts', data={'workout_date': '2026-12-07', 'workout_type': 'Run', 'duration_min': '20'})
    logged_in_client.post('/workouts', data={'workout_date': '2026-12-09', 'workout_type': 'Walk', 'duration_min': '30'})
    logged_in_client.post('/workouts', data={'workout_date': '2026-12-15', 'workout_type': 'Run', 'duration_min': '25'})
    r = logged_in_client.get('/progress?chart=workouts&start=2026-12-07&end=2026-12-20')
    assert b'2 workouts' in r.data and b'1 workouts' in r.data
