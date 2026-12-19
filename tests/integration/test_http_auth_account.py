# Bonus 3: end-to-end HTTP tests with app.test_client() for the auth and account controllers
import pytest

PROTECTED = ["/dashboard", "/profile", "/goals", "/workouts", "/weight", "/water", "/sleep", "/nutrition", "/progress",
             "/routines", "/reports/weekly", "/reports/export"]


def _register(client, email="http@example.com", password="password123", name="Http User"):
    return client.post("/register", data={"name": name, "email": email, "password": password}, follow_redirects=True)


@pytest.mark.parametrize("url", PROTECTED)
def test_protected_pages_redirect_to_login(client, url):
    r = client.get(url)
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_root_redirects_by_login_state(client):
    assert "/login" in client.get("/").headers["Location"]
    _register(client)
    assert "/dashboard" in client.get("/").headers["Location"]


def test_register_login_logout_cycle(client):
    r = _register(client)
    assert b"Account created" in r.data and b"Hello, Http User" in r.data
    client.post("/logout")
    assert client.get("/dashboard").status_code == 302
    assert b"Invalid email or password" in client.post("/login", data={"email": "http@example.com", "password": "wrong"}).data
    r = client.post("/login", data={"email": "http@example.com", "password": "password123"}, follow_redirects=True)
    assert b"Welcome back" in r.data


@pytest.mark.parametrize("data,message", [
    ({"name": "", "email": "a@b.com", "password": "password123"}, b"valid name"),
    ({"name": "X", "email": "not-an-email", "password": "password123"}, b"valid email"),
    ({"name": "X", "email": "a@b.com", "password": "short"}, b"at least 8"),
])
def test_register_validation_messages(client, data, message):
    assert message in client.post("/register", data=data).data


def test_duplicate_email_is_rejected(client):
    _register(client)
    client.post("/logout")
    assert b"already registered" in client.post("/register", data={"name": "Y", "email": "HTTP@example.com", "password": "password123"}).data


def test_forgot_and_reset_password_pages(client, app):
    assert client.get("/forgot-password").status_code == 200
    _register(client); client.post("/logout")
    client.post("/forgot-password", data={"email": "http@example.com"})
    link = app.config["MAIL_OUTBOX"][0]["body"].split("\n")[-1]
    token = link.rsplit("/", 1)[-1]
    assert client.get(f"/reset-password/{token}").status_code == 200
    assert b"do not match" in client.post(f"/reset-password/{token}", data={"password": "newpassword1", "confirm_password": "other"}).data
    assert b"invalid or has expired" in client.post("/reset-password/bogus", data={"password": "newpassword1", "confirm_password": "newpassword1"}).data
    ok = client.post(f"/reset-password/{token}", data={"password": "newpassword1", "confirm_password": "newpassword1"}, follow_redirects=True)
    assert b"password has been updated" in ok.data
    assert client.post("/forgot-password", data={"email": "nobody@example.com"}).status_code == 302
    assert client.post("/forgot-password", data={"email": "invalid"}).status_code == 302


def test_profile_update_and_bmi(logged_in_client):
    c = logged_in_client
    assert c.get("/profile").status_code == 200
    r = c.post("/profile", data={"name": "New Name", "date_of_birth": "2000-01-01", "height_cm": "180", "preferred_units": "metric"}, follow_redirects=True)
    assert b"Profile updated" in r.data
    c.post("/weight", data={"record_date": "2026-12-01", "weight_kg": "81"})
    assert b"25.0" in c.get("/profile").data                     # 81 / 1.8^2
    assert b"positive" in c.post("/profile", data={"name": "N", "height_cm": "-5", "preferred_units": "metric"}).data
    assert b"Invalid measurement unit" in c.post("/profile", data={"name": "N", "preferred_units": "stone"}).data
    assert b"valid name" in c.post("/profile", data={"name": " ", "preferred_units": "metric"}).data


def test_goal_create_update_and_validation(logged_in_client):
    c = logged_in_client
    r = c.post("/goals", data={"goal_type": "daily_calories", "target_value": "2000", "start_date": "2026-12-01"}, follow_redirects=True)
    assert b"Goal saved" in r.data and b"2000" in r.data
    assert b"Choose a valid goal" in c.post("/goals", data={"goal_type": "bad", "target_value": "1", "start_date": "2026-12-01"}).data
    assert b"Start date is required" in c.post("/goals", data={"goal_type": "daily_water", "target_value": "1", "start_date": ""}).data
    assert b"before the start date" in c.post("/goals", data={"goal_type": "daily_water", "target_value": "1", "start_date": "2026-12-05", "end_date": "2026-12-01"}).data
    assert b"Goal updated" in c.post("/goals/1/update", data={"target_value": "2200", "end_date": ""}, follow_redirects=True).data
    assert b"Goal not found" in c.post("/goals/99/update", data={"target_value": "5"}, follow_redirects=True).data
    assert b"positive" in c.post("/goals/1/update", data={"target_value": "0"}, follow_redirects=True).data
    assert b"before the start date" in c.post("/goals/1/update", data={"target_value": "5", "end_date": "2020-01-01"}, follow_redirects=True).data
