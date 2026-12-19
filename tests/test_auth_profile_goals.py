# Member 1 tests: Auth + Profile + Goals

def test_register_and_login(client):
    r=client.post('/register',data={'name':'A User','email':'a@example.com','password':'password123'},follow_redirects=True)
    assert r.status_code==200 and b'Hello, A User' in r.data
    client.post('/logout')
    r=client.post('/login',data={'email':'a@example.com','password':'password123'},follow_redirects=True)
    assert b'Hello, A User' in r.data

def test_duplicate_email(client):
    client.post('/register',data={'name':'A','email':'a@example.com','password':'password123'})
    r=client.post('/register',data={'name':'B','email':'a@example.com','password':'password123'})
    assert b'already registered' in r.data

def test_profile_update(logged_in_client):
    r=logged_in_client.post('/profile',data={'name':'Changed','height_cm':'180','preferred_units':'metric'},follow_redirects=True)
    assert b'Profile updated' in r.data and b'Changed' in r.data

def test_goal(logged_in_client):
    logged_in_client.post('/goals',data={'goal_type':'daily_water','target_value':'2000','start_date':'2026-12-01'})
    assert b'daily_water' in logged_in_client.get('/goals').data

def test_protected_pages_redirect(client):
    r=client.get('/dashboard')
    assert r.status_code==302

def test_goal_update_changes_target(logged_in_client, app):
    # FR-06 'create and update': the target value and end date of an existing goal can be changed
    logged_in_client.post('/goals',data={'goal_type':'daily_water','target_value':'2000','start_date':'2026-12-01'})
    r=logged_in_client.post('/goals/1/update',data={'target_value':'2500','end_date':'2026-12-31'},follow_redirects=True)
    assert b'Goal updated' in r.data and b'2500.0' in r.data
    r=logged_in_client.post('/goals/1/update',data={'target_value':'-1'},follow_redirects=True)
    assert b'Target must be a positive number' in r.data

