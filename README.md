# Smart Health & Fitness Tracker (final delivery plus bonus)

Team: [team number] - [member names and IDs]. Course: CSAI 203, Fall 2026.

A Flask web application where users log workouts, meals and body metrics, set goals, see progress charts, and share
workout routines. It follows the Model-View-Controller pattern and stores data in SQLite.

## What is in this version
- The 20 functional requirements of the SRS (FR-01 to FR-20) and 5 non-functional requirements.
- **Bonus 1**: application factory with Development, Testing and Production configurations (1B), domain-based blueprint
  packages (1A), a repository layer that holds all SQL (1C), and the Singleton, Adapter and Strategy patterns (1D).
- **Bonus 2** (SRS v2): FR-21 workout routines, FR-22 share a routine by link, FR-23 log a workout from a routine,
  FR-24 weekly summary report, FR-25 CSV export.
- **Bonus 3**: end-to-end HTTP tests with `app.test_client()` and a CI gate of at least 80% coverage on controllers and repositories.

## Structure
```
src/__init__.py            create_app(config_name) factory
src/config.py              Development / Testing / Production configuration
src/database/              DatabaseManager (Singleton) and the schema
src/repositories/          Repository layer: every SQL statement lives here
src/models/                Model layer: validation and business rules (adapters.py, strategies.py)
src/controllers/<domain>/  One blueprint package per feature area (auth, account, workout, health, dashboard,
                           nutrition, progress, routines, reports)
src/templates, src/static  View layer
tests/                     Unit tests, plus tests/integration/ (HTTP tests with the Flask test client)
deployment/                schema.sql and seed_data.sql (generated from src/database/schema.py)
docs/bonus/                Notes for the bonus documents and the team split
```

## Run locally
```
python -m venv .venv
.venv\Scripts\activate            (Linux/Mac: source .venv/bin/activate)
pip install -r requirements-dev.txt
copy .env.example .env            (Linux/Mac: cp .env.example .env)   then set SECRET_KEY
python run.py                     http://127.0.0.1:5000  (development configuration)
```

## Run with Docker
The image uses the **production** configuration, which refuses to start with the default secret key.
```
docker build -t smart-health-tracker .
docker run -p 8000:8000 --env-file .env -v "${PWD}/instance:/app/instance" smart-health-tracker
```
(Use `$(pwd)` instead of `${PWD}` on Linux/Mac.) Open http://127.0.0.1:8000.

## Tests and coverage
```
pytest                                                    all tests
pytest --cov=src/controllers --cov=src/repositories --cov-fail-under=80
```
GitHub Actions runs the coverage gate and then builds and smoke-tests the Docker image on every push and pull request.

## Documents
See `docs/` for the SRS, design document and reports, and `docs/bonus/` for the bonus notes.
