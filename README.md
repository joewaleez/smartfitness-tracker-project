# Smart Health & Fitness Tracker

CSAI 203 - Introduction to Software Engineering (Fall 2026), Zewail City.

**Team members:** Yousuf Waleed, Mohammed Hossam, Sara Ehab (add IDs and team number before submission)

A Flask web application that helps users log workouts, meals and calories, track body weight, water intake and sleep, set goals, and view progress charts. The application follows the Model-View-Controller (MVC) pattern and uses SQLite.

## Features (20 of 20 functional requirements, 5 non-functional requirements)

Account and profile: register, login, logout, password reset (FR-01 to FR-05), profile with BMI (FR-04).
Goals: create and update daily calorie, weekly workout, target weight and daily water goals (FR-06).
Workouts: create, edit, delete, history and exercise details (FR-07 to FR-11).
Nutrition: log meals from a food catalogue, edit meal items, calculate calories, daily summary and goal comparison (FR-12 to FR-16).
Health tracking: body weight (FR-17), water with remaining amount to goal (FR-19), sleep including midnight crossing (FR-20).
Progress: weight, workout frequency and calorie-vs-target charts with empty states (FR-18).

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # then edit SECRET_KEY
python run.py                      # open http://127.0.0.1:5000
```

## Run with Docker

```bash
docker build -t smart-health-tracker .
docker run -p 8000:8000 --env-file .env -v "$(pwd)/instance:/app/instance" smart-health-tracker
```

Open http://127.0.0.1:8000. The volume keeps the SQLite database between container restarts.

## Run the tests

```bash
pytest                          # all automated tests
pytest --cov=src                # with coverage
```

## Password reset

No email service is configured. When a reset is requested, the message with the reset link is written to the server log and kept in the in-memory outbox (`app.config["MAIL_OUTBOX"]`). Replace `OutboxMailer.send` in `src/models/mailer.py` with a real mail sender for production.

## Structure (MVC)

- Model: `src/models/` (database access, validation, business rules and calculations)
- View: `src/templates/`, `src/static/`
- Controller: `src/controllers/` (Flask blueprints that handle requests)
- Application factory: `src/__init__.py` (`create_app`)
- Tests: `tests/` (unit tests and NFR checks)
- Docs: `docs/` (SRS, design document, implementation report, final report)
- Deployment: `deployment/` (schema and seed data), `Dockerfile`, `.github/workflows/ci.yml`

## Work split (one branch per member)

| Member | Branch | Controllers | Models | Templates | Tests |
|---|---|---|---|---|---|
| Member 1 - Auth, Profile, Goals, Password reset | `feature/member1-auth-profile-goals` | `auth_controller.py`, `account_controller.py` | `user.py`, `goal.py`, `mailer.py` | `login`, `register`, `forgot_password`, `reset_password`, `profile`, `goals` | `test_auth_profile_goals.py`, `test_password_reset.py` |
| Member 2 - Workouts, Meals, Progress | `feature/member2-workouts` | `workout_controller.py`, `nutrition_controller.py`, `progress_controller.py` | `workout.py`, `meal.py`, `progress.py` | `workouts`, `edit_workout`, `exercises`, `nutrition`, `meal_detail`, `progress` | `test_workouts.py`, `test_nutrition.py`, `test_progress.py` |
| Member 3 - Weight, Water, Sleep, Dashboard, NFR | `feature/member3-health-dashboard` | `health_controller.py`, `dashboard_controller.py` | `health.py` | `dashboard`, `weight`, `water`, `sleep` | `test_health_dashboard.py`, `test_nfr.py` |

Shared files (change them only after telling the team): `src/__init__.py`, `src/controllers/helpers.py`, `src/models/database.py`, `src/templates/base.html`, `src/static/style.css`, `tests/conftest.py`.

## Documents

- `docs/software_srs.docx` - Software Requirements Specification (Phase 2)
- `docs/Smart_Health_Fitness_Tracker_Design_Document_phase3.docx` - Design document (Phase 3)
- `docs/Phase4_Implementation_Report.pdf` - Core functionality report (Phase 4)
- `docs/FinalReport.pdf` - Testing, user and technical documentation (Phase 5)
