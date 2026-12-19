# Phase 5 + Bonus work distribution

The team members and IDs below are taken from the supplied Phase 5 report. The assigned TeamID was not present in the supplied files and must be filled in before submission.

## Member 1 — Yousuf Waleed (202400564)
**Branch:** `bonus/yousuf-architecture`

Owns the application foundation and account/goals vertical slice:
- `src/__init__.py`, `src/config.py`
- `src/repositories/database_repository.py`, `src/repositories/schema_repository.py`
- `src/repositories/user_repository.py`, `src/repositories/goal_repository.py`
- `src/models/database.py`, `src/models/user.py`, `src/models/goal.py`
- `src/services/calorie_strategy.py`
- `tests/test_bonus_architecture.py`
- `.github/workflows/ci.yml`, `.gitignore`, `.dockerignore`, `.env.example`

**Must hand in:** the factory/configuration implementation, repository foundation, the auth/profile/goals repository migration, Strategy implementation and its tests, plus a PR with test/coverage evidence.

## Member 2 — Mohammed Hossam (202401639)
**Branch:** `bonus/mohammed-routines-records`

Owns the workout/routine/personal-record vertical slice, including FR-10 workout-history filters:
- `src/controllers/routine_controller.py`
- `src/repositories/workout_domain_repository.py`, `src/repositories/routine_service_repository.py`, `src/repositories/workout_repository.py`
- `src/models/workout.py`, `src/models/routine.py`
- `src/templates/routines.html`, `src/templates/personal_records.html`
- `tests/test_bonus_routines.py`
- Route names and view content for workout/routine pages; submit required navigation link names to Member 3 for shared navigation integration

**Must hand in:** FR-10 date/type filters, routine creation/list/delete, starting a workout from a routine, personal records, corresponding views, owner-isolation validation and tests, plus a PR.

## Member 3 — Sara Ehab (202401779)
**Branch:** `bonus/sara-export-summary`

Owns the nutrition/progress and personal reporting vertical slice:
- `src/controllers/export_controller.py`, `src/controllers/insights_controller.py`
- `src/repositories/meal_repository.py`, `src/repositories/progress_repository.py`, `src/repositories/health_repository.py`, `src/repositories/insights_repository.py`, `src/repositories/export_repository.py`
- `src/adapters/csv_export_adapter.py`
- `src/models/meal.py`, `src/models/progress.py`, `src/models/health.py`
- `src/templates/weekly_summary.html`
- `tests/test_bonus_reports.py`
- All new feature navigation links in `src/templates/base.html` (integration owner; coordinate route names with Member 2)

**Must hand in:** authenticated CSV export, weekly summary, CSV adapter, the nutrition/progress/health repository migration, tests and a PR.

## Shared integration files

These need coordinated review because they connect multiple vertical slices:
- `src/repositories/schema_repository.py` — repository/schema owner is Member 1; Member 2 supplies and tests the routine table definitions through a coordinated PR.
- `src/__init__.py` — registers all Blueprints.
- `src/templates/base.html` and `src/static/style.css` — navigation and shared presentation.
- `README.md`, `docs/CSAI203_SRS_v2_*.docx/.pdf`, `docs/CSAI203_Design_v2_*.docx/.pdf`, and the bonus report.

Each member should make regular commits on their own branch, open a descriptive PR, merge before submission, and retain the branch. Do not submit a branch name as proof by itself: the commit history and PR must show the actual contribution. All three members should understand the complete project for the lab discussion.
