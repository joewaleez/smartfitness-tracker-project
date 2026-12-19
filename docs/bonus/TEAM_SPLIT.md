# Team split for the bonus work

All three people own a vertical slice (model + repository + controller + templates + tests), as the course requires.
Line counts are non-blank lines (style.css is unchanged from Phase 5 and not counted).

| | Person A: Accounts + Foundation | Person B: Workouts, Health + Routines | Person C: Nutrition, Progress + Reports |
|---|---|---|---|
| Code and test lines | 1075 | 1026 | 1066 |
| Files | 38 | 33 | 24 |
| Bonus items | 1B Application Factory, 1D Singleton, 1D Adapter | 1A Blueprints, 1C Repository pattern | 1D Strategy, Bonus 2 reports/export, Bonus 3 coverage |
| New requirements | none (owns the shared foundation) | FR-21, FR-22, FR-23 | FR-24, FR-25 |
| Suggested branch | `bonus/accounts-foundation` | `bonus/workouts-routines` | `bonus/nutrition-progress-reports` |

## Person A files
- `src/__init__.py`
- `src/config.py`
- `src/database/__init__.py`
- `src/database/manager.py`
- `src/database/schema.py`
- `src/models/__init__.py`
- `src/models/adapters.py`
- `src/models/mailer.py`
- `src/models/user.py`
- `src/models/goal.py`
- `src/repositories/base.py`
- `src/repositories/user_repository.py`
- `src/repositories/goal_repository.py`
- `src/controllers/auth/__init__.py`
- `src/controllers/auth/routes.py`
- `src/controllers/account/__init__.py`
- `src/controllers/account/routes.py`
- `src/controllers/dashboard/__init__.py`
- `src/controllers/dashboard/routes.py`
- `src/templates/dashboard.html`
- `src/templates/login.html`
- `src/templates/register.html`
- `src/templates/forgot_password.html`
- `src/templates/reset_password.html`
- `src/templates/profile.html`
- `src/templates/goals.html`
- `tests/test_auth_profile_goals.py`
- `tests/test_password_reset.py`
- `tests/integration/test_http_auth_account.py`
- `deployment/schema.sql`
- `deployment/seed_data.sql`
- `Dockerfile`
- `.dockerignore`
- `.env.example`
- `run.py`
- `requirements.txt`
- `requirements-dev.txt`
- `.github/workflows/ci.yml`

## Person B files
- `src/repositories/__init__.py`
- `src/repositories/workout_repository.py`
- `src/repositories/health_repository.py`
- `src/repositories/routine_repository.py`
- `src/models/workout.py`
- `src/models/health.py`
- `src/models/routine.py`
- `src/controllers/__init__.py`
- `src/controllers/helpers.py`
- `src/controllers/workout/__init__.py`
- `src/controllers/workout/routes.py`
- `src/controllers/health/__init__.py`
- `src/controllers/health/routes.py`
- `src/controllers/routines/__init__.py`
- `src/controllers/routines/routes.py`
- `src/templates/base.html`
- `src/templates/workouts.html`
- `src/templates/edit_workout.html`
- `src/templates/exercises.html`
- `src/templates/weight.html`
- `src/templates/water.html`
- `src/templates/sleep.html`
- `src/templates/routines.html`
- `src/templates/routine_detail.html`
- `src/templates/routine_shared.html`
- `src/static/style.css`
- `tests/conftest.py`
- `tests/test_workouts.py`
- `tests/test_health_dashboard.py`
- `tests/test_routines.py`
- `tests/integration/test_http_tracking.py`
- `tests/test_design_patterns.py`
- `pytest.ini`

## Person C files
- `src/repositories/meal_repository.py`
- `src/repositories/progress_repository.py`
- `src/repositories/report_repository.py`
- `src/models/meal.py`
- `src/models/progress.py`
- `src/models/strategies.py`
- `src/models/report.py`
- `src/models/exporter.py`
- `src/controllers/nutrition/__init__.py`
- `src/controllers/nutrition/routes.py`
- `src/controllers/progress/__init__.py`
- `src/controllers/progress/routes.py`
- `src/controllers/reports/__init__.py`
- `src/controllers/reports/routes.py`
- `src/templates/nutrition.html`
- `src/templates/meal_detail.html`
- `src/templates/progress.html`
- `src/templates/weekly_report.html`
- `src/templates/export.html`
- `tests/test_nutrition.py`
- `tests/test_nfr.py`
- `tests/test_progress.py`
- `tests/test_report_export.py`
- `tests/integration/test_http_nutrition_progress.py`

## Merge order
1. A first (factory, DatabaseManager, config, Docker, CI). 2. B. 3. C.
`src/repositories/__init__.py` and `src/controllers/__init__.py` (owned by B) list every module, so the CI is green
only after all three branches are merged. Do not delete any branch after merging.
