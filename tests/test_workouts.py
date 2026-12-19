# Member 2 tests: Workouts + Exercises

def test_workout_crud_and_exercise(logged_in_client):
    r=logged_in_client.post('/workouts',data={'workout_date':'2026-12-01','workout_type':'Running','duration_min':'30'},follow_redirects=True)
    assert b'Running' in r.data
    # first workout id is 1 in the isolated test database
    r=logged_in_client.post('/workouts/1/exercises',data={'exercise_name':'Squat','sets':'3','repetitions':'10'},follow_redirects=True)
    assert b'Squat' in r.data
    r=logged_in_client.post('/workouts/1/edit',data={'workout_date':'2026-12-02','workout_type':'Strength','duration_min':'40'},follow_redirects=True)
    assert b'Strength' in r.data
    r=logged_in_client.post('/workouts/1/delete',follow_redirects=True)
    assert b'No workouts recorded' in r.data


def test_workout_history_filters_by_date_and_type(logged_in_client):
    logged_in_client.post('/workouts', data={
        'workout_date': '2026-12-01', 'workout_type': 'Strength',
        'duration_min': '40', 'notes': 'Weights'
    })
    logged_in_client.post('/workouts', data={
        'workout_date': '2026-12-05', 'workout_type': 'Running',
        'duration_min': '30', 'notes': 'Run'
    })
    logged_in_client.post('/workouts', data={
        'workout_date': '2026-12-07', 'workout_type': 'Strength',
        'duration_min': '50', 'notes': 'Weights'
    })
    response = logged_in_client.get(
        '/workouts?start_date=2026-12-01&end_date=2026-12-06&workout_type=strength'
    )
    assert response.status_code == 200
    assert b'2026-12-01' in response.data
    assert b'2026-12-05' not in response.data
    assert b'2026-12-07' not in response.data


def test_workout_history_rejects_reversed_date_filter(logged_in_client):
    response = logged_in_client.get('/workouts?start_date=2026-12-10&end_date=2026-12-01')
    assert response.status_code == 200
    assert b'Enter valid dates' in response.data
