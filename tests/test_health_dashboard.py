# Member 3 tests: Weight + Water + Sleep + Dashboard

def test_weight_water_sleep(logged_in_client):
    logged_in_client.post('/weight',data={'record_date':'2026-12-01','weight_kg':'65'})
    assert b'65.0 kg' in logged_in_client.get('/weight').data
    logged_in_client.post('/water',data={'record_date':'2026-12-01','amount_ml':'500'})
    assert b'500 ml' in logged_in_client.get('/water?date=2026-12-01').data
    logged_in_client.post('/sleep',data={'sleep_date':'2026-12-01','bedtime':'23:00','wake_up_time':'07:00'})
    assert b'8.0 hours' in logged_in_client.get('/sleep').data


def test_water_remaining_to_daily_goal(logged_in_client):
    # FR-19: the water page shows the remaining amount to the configured daily goal
    logged_in_client.post('/goals', data={'goal_type': 'daily_water', 'target_value': '2000', 'start_date': '2026-12-01'})
    logged_in_client.post('/water', data={'record_date': '2026-12-05', 'amount_ml': '500'})
    r = logged_in_client.get('/water?date=2026-12-05')
    assert b'1500 ml' in r.data and b'remaining to reach it' in r.data
