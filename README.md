# Smart Health & Fitness Tracker

CSAI 203 - Introduction to Software Engineering (Fall 2026)

**Team members:** Member 1: Yousuf Waleed 202400564 / Member 2: Sara Ehab 202401779 / Member 3: Mohammed Hossam Eldin 202401639

A Flask (MVC) web app to track workouts, weight, water, sleep and fitness goals.

## Run
```bash
pip install -r requirements.txt
python run.py
python -m pytest
```

## Work split (one branch per member)

| Member | Branch | Controllers | Models | Templates | Tests |
|---|---|---|---|---|---|
| 1 - Auth, Profile, Goals | `feature/joewaleez-auth-profile-goals` | `auth_controller.py`, `account_controller.py` | `user.py`, `goal.py` | `login`, `register`, `profile`, `goals` | `test_auth_profile_goals.py` |
| 2 - Workouts, Exercises | `feature/s-sarahahmed-workouts` | `workout_controller.py` | `workout.py` | `workouts`, `edit_workout`, `exercises` | `test_workouts.py` |
| 3 - Weight, Water, Sleep, Dashboard | `feature/s-mohammedhassanin-boop-health-dashboard` | `health_controller.py`, `dashboard_controller.py` | `health.py` | `dashboard`, `weight`, `water`, `sleep` | `test_health_dashboard.py` |

Shared files (change them only after telling the team): `src/__init__.py`,
`src/controllers/helpers.py`, `src/models/database.py`, `src/templates/base.html`,
`src/static/style.css`, `tests/conftest.py`.

## Structure (MVC)
- Model: `src/models/`
- View: `src/templates/`, `src/static/`
- Controller: `src/controllers/`
- Tests: `tests/`, Docs: `docs/`, Deployment: `deployment/`
