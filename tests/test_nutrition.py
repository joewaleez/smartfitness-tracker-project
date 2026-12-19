from contextlib import closing
# Nutrition tests (FR-12 to FR-16): meal logging, calorie calculation, item editing, daily summary, goal comparison
import sqlite3
from src.models import meal, goal

CHICKEN, RICE, BANANA = 6, 2, 12   # food_ids from the seed catalogue (see database.py)


def _count(db_path, table):
    with closing(sqlite3.connect(db_path)) as c:
        return c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_log_meal_calculates_calories(logged_in_client):
    # FR-12 + FR-14: 2 servings of chicken (165 kcal each) + 1 banana (105 kcal) = 435 kcal
    r = logged_in_client.post('/nutrition', data={
        'meal_date': '2026-12-01', 'meal_type': 'lunch',
        'food_id': [str(CHICKEN), str(BANANA), '', ''], 'quantity': ['2', '1', '', '']}, follow_redirects=True)
    assert b'Meal saved' in r.data and b'435.0 kcal' in r.data
    r = logged_in_client.get('/nutrition?date=2026-12-01')
    assert b'Grilled chicken breast' in r.data and b'435.0 kcal' in r.data


def test_meal_items_can_be_edited_and_removed(app):
    # FR-13: add, change quantity, and remove items; the meal total is recalculated after each change
    db = app.config['DATABASE']
    from src.models.user import User
    uid = User.register(db, 'Editor', 'editor@example.com', 'password123')
    mid = meal.create_meal(db, uid, '2026-12-02', 'dinner', [(CHICKEN, 1)])
    assert meal.get_meal(db, uid, mid)['total_calories'] == 165
    meal.add_item(db, uid, mid, RICE, 1)
    assert meal.get_meal(db, uid, mid)['total_calories'] == 370
    first_item = meal.get_meal(db, uid, mid)['items'][0]['meal_item_id']
    meal.update_item_quantity(db, uid, first_item, 2)
    assert meal.get_meal(db, uid, mid)['total_calories'] == 535
    meal.remove_item(db, uid, first_item)
    assert meal.get_meal(db, uid, mid)['total_calories'] == 205


def test_meal_must_keep_one_item(app):
    # FR-13 rule: a meal cannot be left with zero items
    db = app.config['DATABASE']
    from src.models.user import User
    uid = User.register(db, 'Keeper', 'keeper@example.com', 'password123')
    mid = meal.create_meal(db, uid, '2026-12-02', 'snack', [(BANANA, 1)])
    only_item = meal.get_meal(db, uid, mid)['items'][0]['meal_item_id']
    try:
        meal.remove_item(db, uid, only_item)
        assert False, "expected ValueError"
    except ValueError as e:
        assert 'at least one food item' in str(e)


def test_invalid_meal_is_not_saved(logged_in_client, app):
    # FR-12 validation + NFR-04: a zero quantity must be rejected and nothing persisted
    db = app.config['DATABASE']
    before = _count(db, 'meals')
    r = logged_in_client.post('/nutrition', data={
        'meal_date': '2026-12-01', 'meal_type': 'breakfast',
        'food_id': [str(BANANA)], 'quantity': ['0']}, follow_redirects=True)
    assert b'Quantity must be greater than zero' in r.data
    assert _count(db, 'meals') == before
    assert _count(db, 'meal_items') == 0


def test_daily_summary_empty_state(logged_in_client):
    # FR-15: a day without meals shows a total of zero with a clear empty state
    r = logged_in_client.get('/nutrition?date=2030-01-01')
    assert b'0.0 kcal' in r.data and b'No meals recorded for 2030-01-01' in r.data


def test_goal_comparison_below_target(logged_in_client, app):
    # FR-16: 435 kcal against a 2000 kcal target is 1565 kcal below
    logged_in_client.post('/goals', data={'goal_type': 'daily_calories', 'target_value': '2000', 'start_date': '2026-12-01'})
    logged_in_client.post('/nutrition', data={'meal_date': '2026-12-03', 'meal_type': 'lunch',
                                              'food_id': [str(CHICKEN), str(BANANA)], 'quantity': ['2', '1']})
    r = logged_in_client.get('/nutrition?date=2026-12-03')
    assert b'1565.0 kcal below your daily target of 2000 kcal' in r.data


def test_goal_comparison_unavailable_without_target(logged_in_client):
    # FR-16 alternative flow: no calorie target means the user is asked to set one
    r = logged_in_client.get('/nutrition?date=2026-12-04')
    assert b'No daily calorie target set' in r.data


def test_active_goal_respects_dates(app):
    # FR-16: only the goal whose period covers the day is active
    db = app.config['DATABASE']
    from src.models.user import User
    uid = User.register(db, 'Dated', 'dated@example.com', 'password123')
    goal.add_goal(db, uid, 'daily_calories', 1800, '2026-01-01', '2026-06-30')
    assert goal.active_goal(db, uid, 'daily_calories', '2026-03-01')['target_value'] == 1800
    assert goal.active_goal(db, uid, 'daily_calories', '2026-07-01') is None


def test_meal_edit_flow_over_http(logged_in_client, app):
    # FR-13 through the UI: add an item, change its servings, remove it, then delete the meal
    logged_in_client.post('/nutrition', data={'meal_date': '2026-12-06', 'meal_type': 'breakfast',
                                              'food_id': ['1'], 'quantity': ['1']})
    with closing(sqlite3.connect(app.config['DATABASE'])) as c:
        mid = c.execute("SELECT meal_id FROM meals").fetchone()[0]
    r = logged_in_client.post(f'/nutrition/{mid}/items', data={'food_id': str(BANANA), 'quantity': '2'}, follow_redirects=True)
    assert b'Food item added' in r.data and b'288.0 kcal' in r.data  # 1 x 78 egg + 2 x 105 banana
    with closing(sqlite3.connect(app.config['DATABASE'])) as c:
        item_id = c.execute("SELECT meal_item_id FROM meal_items WHERE food_id=1").fetchone()[0]
    r = logged_in_client.post(f'/nutrition/items/{item_id}/update', data={'quantity': '3'}, follow_redirects=True)
    assert b'Quantity updated' in r.data and b'444.0 kcal' in r.data  # 3 x 78 egg + 2 x 105 banana
    r = logged_in_client.post(f'/nutrition/items/{item_id}/delete', follow_redirects=True)
    assert b'Food item removed' in r.data
    r = logged_in_client.post(f'/nutrition/{mid}/delete', follow_redirects=True)
    assert b'Meal deleted' in r.data and b'No meals recorded' in r.data
