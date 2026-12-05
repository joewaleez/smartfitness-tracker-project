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
