# Bonus notes (working notes, not a submission document)

Use these notes to find the code behind each bonus item. The submitted documents (bonus report, SRS v2, design v2)
must be written by the team in its own words, with the updated UML diagrams drawn by the team.

## Where each bonus item lives
| Item | Implementation | Verified by |
|---|---|---|
| 1A Blueprints | `src/controllers/<domain>/` packages, registered in `src/controllers/__init__.py` | `test_blueprints_are_registered_per_domain` |
| 1B Application factory | `src/__init__.py` (`create_app(config_name)`), `src/config.py` | `test_factory_*`, `test_legacy_dict_argument_*` |
| 1C Repository | `src/repositories/*.py`; models call repositories, controllers call models | `test_sql_only_lives_in_the_repository_layer` |
| 1D Singleton | `DatabaseManager` in `src/database/manager.py` | `test_database_manager_*` |
| 1D Adapter | `PasswordHasherPort` and `WerkzeugPasswordHasher`, `MailerPort` and `OutboxMailer` in `src/models/adapters.py`, `mailer.py` | `test_password_hasher_adapter_can_be_swapped`, `test_mailer_adapter_*` |
| 1D Strategy | `ChartStrategy` classes in `src/models/strategies.py`, used by `controllers/progress/routes.py` | `test_chart_strategies_are_interchangeable` |
| 2 Requirements evolution | FR-21 to FR-25 (below) | `tests/test_routines.py`, `tests/test_report_export.py` |
| 3 Integration suite | `tests/integration/*.py` with `app.test_client()`; CI gate in `.github/workflows/ci.yml` | 99% on controllers and repositories |

## Layer rule (good for the oral defense)
Controller -> Model -> Repository -> DatabaseManager (Singleton) -> SQLite. A controller never imports a repository
or sqlite3, and only repositories contain SQL; a test enforces this.

## The five new functional requirements
- **FR-21 Workout routines.** A user saves a named routine (up to 30 exercises with sets, repetitions, distance, load).
  Blank rows are ignored; a name and at least one exercise are required; negative numbers are rejected.
- **FR-22 Share a routine.** The owner creates a random link (`/shared/routine/<token>`). Anyone can open it without
  logging in; the page shows only the routine, never the owner. The owner can revoke the link, after which it returns 404.
- **FR-23 Log a workout from a routine.** The user picks a date and duration; a workout is created with the routine's
  exercises copied into it, in one transaction. Invalid dates or durations create nothing.
- **FR-24 Weekly summary.** For the 7 days ending on a chosen date: workout count and minutes, average calories per
  logged day, average water per logged day, average sleep hours, and weight change.
- **FR-25 CSV export.** Workouts or meal items for a date range (maximum one year) as a CSV download. Cells that start
  with `=`, `+`, `-` or `@` are prefixed with an apostrophe so spreadsheets do not run them as formulas.

## Trade-offs to be ready to explain
- **Repository layer:** controllers and models are easy to test and storage can change, but there are more files and
  a model function often just forwards to a repository method.
- **Singleton:** one place for connection rules; the cost is hidden shared state, so tests use temporary database paths
  and `DatabaseManager.reset()`.
- **Adapter:** the hashing and mail libraries can be replaced without touching the User model; the cost is one extra layer.
- **Strategy:** a new chart is one new class and the controller does not change; the cost is a small class per chart.
- **Factory with config classes:** isolated apps per environment; production refuses the default secret key on purpose.
