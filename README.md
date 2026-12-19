# Smart Health & Fitness Tracker

CSAI 203 - Introduction to Software Engineering (Fall 2026), Zewail City.

**Team members:** Yousuf Waleed (202400564), Mohammed Hossam (202401639), Sara Ehab (202401779). Add the assigned TeamID before submission.

A Flask web application that helps users log workouts, meals and calories, track body weight, water intake and sleep, set goals, and view progress charts. The application follows the Model-View-Controller (MVC) pattern and uses SQLite.

## Features (25 functional requirements: FR-01 to FR-25; 5 non-functional requirements)

Account and profile: register, login, logout, password reset (FR-01 to FR-05), profile with BMI (FR-04).
Goals: create and update daily calorie, weekly workout, target weight and daily water goals (FR-06).
Workouts: create, edit, delete, history with date/type filters, and exercise details (FR-07 to FR-11).
Nutrition: log meals from a food catalogue, edit meal items, calculate calories, daily summary and goal comparison (FR-12 to FR-16).
Health tracking: body weight (FR-17), water with remaining amount to goal (FR-19), sleep including midnight crossing (FR-20).
Progress: weight, workout frequency and calorie-vs-target charts with empty states (FR-18).

## Phase 5 Bonus features (FR-21 to FR-25)

- FR-21: Create and manage reusable workout routines with exercise details.
- FR-22: Start a workout from a saved routine; its exercise entries are copied into the new workout.
- FR-23: Download an authenticated CSV export of profile, goals, workouts, exercises, meals, weight, water and sleep data.
- FR-24: View a rolling seven-day activity summary for workouts, calories, water and sleep.
- FR-25: View personal exercise records (maximum load, distance and repetitions).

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
pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

## Password reset

No email service is configured. When a reset is requested, the message with the reset link is written to the server log and kept in the in-memory outbox (`app.config["MAIL_OUTBOX"]`). Replace `OutboxMailer.send` in `src/models/mailer.py` with a real mail sender for production.

## Design patterns and architecture

- MVC remains the application structure: controllers handle HTTP, model facades expose repository-backed domain operations, and Jinja templates render views.
- Flask Blueprints divide the application into domain modules.
- `create_app(config_name)` is the application factory and supports development, testing and production settings.
- `src/repositories/` provides the SQLite repository boundary; `DatabaseManager` is a Singleton that centralizes connection lifecycle.
- `src/services/calorie_strategy.py` applies Strategy to calorie-goal status classification.
- `src/adapters/csv_export_adapter.py` adapts application records into a downloadable CSV HTTP response.

## Structure (MVC)

- Model: `src/models/` (stable domain facades and business-facing operations)
- View: `src/templates/`, `src/static/`
- Repository: `src/repositories/` (SQL queries, transactions, schema and data access)
- Controller: `src/controllers/` (Flask blueprints that handle requests; no SQL)
- Application factory: `src/__init__.py` (`create_app`)
- Tests: `tests/` (unit tests and NFR checks)
- Docs: `docs/` (SRS, design document, implementation report, final report)
- Deployment: `deployment/` (schema and seed data), `Dockerfile`, `.github/workflows/ci.yml`

## Work split (one branch per member)

| Member | Branch | Controllers | Models | Templates | Tests |
|---|---|---|---|---|---|
| Yousuf Waleed - Auth/profile/goals + app factory, config, repository foundation, CI | `bonus/yousuf-architecture` | `auth_controller.py`, `account_controller.py` | `user_repository.py`, `goal_repository.py`, `database_repository.py`, `schema_repository.py`, `config.py` | auth/profile/goals templates | `test_auth_profile_goals.py`, `test_password_reset.py`, `test_bonus_architecture.py` |
| Mohammed Hossam - Workouts, routines and personal records | `bonus/mohammed-routines-records` | `workout_controller.py`, `routine_controller.py` | `workout_domain_repository.py`, `routine_service_repository.py`, `workout_repository.py` | workouts with filters, exercises, routines, personal records | `test_workouts.py`, `test_bonus_routines.py` |
| Sara Ehab - Nutrition, progress, export and weekly summary | `bonus/sara-export-summary` | `nutrition_controller.py`, `progress_controller.py`, `export_controller.py`, `insights_controller.py` | `meal_repository.py`, `progress_repository.py`, `health_repository.py`, `export_repository.py`, `insights_repository.py`, CSV adapter | nutrition, progress, weekly summary | `test_nutrition.py`, `test_progress.py`, `test_health_dashboard.py`, `test_bonus_reports.py` |

Shared integration files (coordinate changes through PR review): `src/__init__.py`, `src/models/database.py`, `src/templates/base.html`, `src/static/style.css`, `.github/workflows/ci.yml`. Keep the three bonus branches; merge them through descriptive Pull Requests and do not delete them.

## Documents

- `docs/software_srs.docx` - Software Requirements Specification (Phase 2)
- `docs/Smart_Health_Fitness_Tracker_Design_Document_phase3.docx` - Design document (Phase 3)
- `docs/Phase4_Implementation_Report.pdf` - Core functionality report (Phase 4)
- `docs/FinalReport.pdf` - Testing, user and technical documentation (Phase 5)
- `docs/CSAI203_SRS_v2_TeamID_202400564.pdf` - Versioned SRS with FR-21 to FR-25 (Bonus only)
- `docs/CSAI203_Design_v2_TeamID_202400564.pdf` - Updated design and UML diagrams (Bonus only)
- `docs/CSAI203_BonusReport_TeamID_202400564.pdf` - Bonus checklist and architecture/test evidence
- `docs/FinalReport_Addendum.pdf` - Updated test/coverage and architecture status
- `docs/TEAM_WORK_SPLIT.md` - Per-member branch, file and deliverable assignments
- `docs/coverage_local.txt` - Local pytest-cov evidence
