from src.models.database import get_db

MEAL_TYPES = ("breakfast", "lunch", "dinner", "snack")
MAX_ITEMS_PER_MEAL = 20


def _positive_quantity(value):
    try:
        q = float(value)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a number.")
    if q <= 0:
        raise ValueError("Quantity must be greater than zero.")
    return q


def foods(path):
    """Food catalogue used by the meal forms (FR-13). Every entry has a valid calorie value."""
    with get_db(path) as db:
        return [dict(x) for x in db.execute("SELECT * FROM food_items ORDER BY name")]


def _food(db, food_id):
    row = db.execute("SELECT * FROM food_items WHERE food_id=?", (food_id,)).fetchone()
    if not row:
        raise ValueError("Choose a food item from the list.")
    return dict(row)


def create_meal(path, uid, day, meal_type, items):
    """Save a meal and its items in one transaction (FR-12, FR-14).

    items: list of (food_id, quantity) tuples. Calories are calculated as quantity x calories_per_serving.
    Nothing is saved if any value is invalid.
    """
    if not day:
        raise ValueError("Meal date is required.")
    if meal_type not in MEAL_TYPES:
        raise ValueError("Choose a meal category: breakfast, lunch, dinner or snack.")
    if not items:
        raise ValueError("Add at least one food item to the meal.")
    if len(items) > MAX_ITEMS_PER_MEAL:
        raise ValueError(f"A meal can contain at most {MAX_ITEMS_PER_MEAL} food items.")
    prepared = []
    for food_id, quantity in items:
        prepared.append((food_id, _positive_quantity(quantity)))
    with get_db(path) as db:
        cur = db.execute("INSERT INTO meals(user_id,meal_date,meal_type) VALUES(?,?,?)", (uid, day, meal_type))
        meal_id = cur.lastrowid
        for food_id, quantity in prepared:
            food = _food(db, food_id)
            kcal = round(quantity * food["calories_per_serving"], 2)
            db.execute("INSERT INTO meal_items(meal_id,food_id,quantity,calculated_calories) VALUES(?,?,?,?)",
                       (meal_id, food["food_id"], quantity, kcal))
        return meal_id


def _owned_meal(db, uid, meal_id):
    row = db.execute("SELECT * FROM meals WHERE meal_id=? AND user_id=?", (meal_id, uid)).fetchone()
    return dict(row) if row else None


def _meal_items(db, meal_id):
    return [dict(x) for x in db.execute(
        """SELECT mi.meal_item_id, mi.food_id, mi.quantity, mi.calculated_calories, f.name, f.serving_description,
                  f.calories_per_serving
           FROM meal_items mi JOIN food_items f ON f.food_id = mi.food_id
           WHERE mi.meal_id=? ORDER BY mi.meal_item_id""", (meal_id,))]


def get_meal(path, uid, meal_id):
    with get_db(path) as db:
        meal = _owned_meal(db, uid, meal_id)
        if not meal:
            return None
        items = _meal_items(db, meal_id)
        meal["items"] = items
        meal["total_calories"] = round(sum(i["calculated_calories"] for i in items), 2)
        return meal


def add_item(path, uid, meal_id, food_id, quantity):
    q = _positive_quantity(quantity)
    with get_db(path) as db:
        if not _owned_meal(db, uid, meal_id):
            raise ValueError("Meal not found.")
        count = db.execute("SELECT COUNT(*) FROM meal_items WHERE meal_id=?", (meal_id,)).fetchone()[0]
        if count >= MAX_ITEMS_PER_MEAL:
            raise ValueError(f"A meal can contain at most {MAX_ITEMS_PER_MEAL} food items.")
        food = _food(db, food_id)
        kcal = round(q * food["calories_per_serving"], 2)
        db.execute("INSERT INTO meal_items(meal_id,food_id,quantity,calculated_calories) VALUES(?,?,?,?)",
                   (meal_id, food["food_id"], q, kcal))


def update_item_quantity(path, uid, meal_item_id, quantity):
    q = _positive_quantity(quantity)
    with get_db(path) as db:
        row = db.execute("""SELECT mi.meal_item_id, f.calories_per_serving FROM meal_items mi
                            JOIN meals m ON m.meal_id = mi.meal_id JOIN food_items f ON f.food_id = mi.food_id
                            WHERE mi.meal_item_id=? AND m.user_id=?""", (meal_item_id, uid)).fetchone()
        if not row:
            raise ValueError("Meal item not found.")
        kcal = round(q * row["calories_per_serving"], 2)
        db.execute("UPDATE meal_items SET quantity=?, calculated_calories=? WHERE meal_item_id=?",
                   (q, kcal, meal_item_id))


def remove_item(path, uid, meal_item_id):
    with get_db(path) as db:
        row = db.execute("""SELECT mi.meal_id FROM meal_items mi JOIN meals m ON m.meal_id = mi.meal_id
                            WHERE mi.meal_item_id=? AND m.user_id=?""", (meal_item_id, uid)).fetchone()
        if not row:
            raise ValueError("Meal item not found.")
        left = db.execute("SELECT COUNT(*) FROM meal_items WHERE meal_id=?", (row["meal_id"],)).fetchone()[0]
        if left <= 1:
            raise ValueError("A meal must keep at least one food item. Delete the meal instead.")
        db.execute("DELETE FROM meal_items WHERE meal_item_id=?", (meal_item_id,))
        return row["meal_id"]


def delete_meal(path, uid, meal_id):
    with get_db(path) as db:
        cur = db.execute("DELETE FROM meals WHERE meal_id=? AND user_id=?", (meal_id, uid))
        return cur.rowcount > 0


def meal_id_for_item(path, uid, meal_item_id):
    with get_db(path) as db:
        row = db.execute("""SELECT mi.meal_id FROM meal_items mi JOIN meals m ON m.meal_id = mi.meal_id
                            WHERE mi.meal_item_id=? AND m.user_id=?""", (meal_item_id, uid)).fetchone()
        return row["meal_id"] if row else None


def daily_summary(path, uid, day):
    """All of the user's meals for one date with item breakdown and the day total (FR-15).

    One query for meals, one for items (no per-meal queries), so the page stays fast as data grows.
    """
    with get_db(path) as db:
        meals = [dict(x) for x in db.execute(
            "SELECT * FROM meals WHERE user_id=? AND meal_date=? ORDER BY meal_id", (uid, day))]
        if not meals:
            return {"date": day, "meals": [], "total_calories": 0.0}
        ids = [m["meal_id"] for m in meals]
        placeholders = ",".join("?" * len(ids))
        rows = db.execute(
            f"""SELECT mi.meal_id, mi.meal_item_id, mi.quantity, mi.calculated_calories, f.name, f.serving_description
                FROM meal_items mi JOIN food_items f ON f.food_id = mi.food_id
                WHERE mi.meal_id IN ({placeholders}) ORDER BY mi.meal_item_id""", ids).fetchall()
    by_meal = {m["meal_id"]: {**m, "items": [], "total_calories": 0.0} for m in meals}
    for r in rows:
        meal = by_meal[r["meal_id"]]
        meal["items"].append(dict(r))
        meal["total_calories"] = round(meal["total_calories"] + r["calculated_calories"], 2)
    total = round(sum(m["total_calories"] for m in by_meal.values()), 2)
    return {"date": day, "meals": list(by_meal.values()), "total_calories": total}


def compare_with_goal(total, target):
    """FR-16: below / at / above, compared at whole-kcal precision."""
    diff = round(total - target, 2)
    if round(total) == round(target):
        status = "at"
    elif total < target:
        status = "below"
    else:
        status = "above"
    return {"target": target, "difference": diff, "status": status}
