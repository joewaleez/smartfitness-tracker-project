from datetime import date
from flask import Blueprint, current_app, session, render_template, request, redirect, url_for, flash, abort
from src.controllers.helpers import login_required
from src.models import meal, goal

nutrition_bp = Blueprint("nutrition", __name__)


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValueError("Choose a food item from the list.")


def _items_from_form(form):
    """Read the parallel food_id / quantity rows of the meal form. Completely blank rows are ignored."""
    items = []
    for food_id, quantity in zip(form.getlist("food_id"), form.getlist("quantity")):
        if not food_id and not quantity:
            continue
        if not food_id or not quantity:
            raise ValueError("Each food row needs both a food item and a quantity.")
        items.append((_int(food_id), quantity))
    return items


def _selected_day():
    return request.args.get("date") or date.today().isoformat()


@nutrition_bp.route("/nutrition", methods=["GET", "POST"])
@login_required
def summary():
    p = current_app.config["DATABASE"]
    uid = session["user_id"]
    if request.method == "POST":
        try:
            meal_id = meal.create_meal(p, uid, request.form.get("meal_date"), request.form.get("meal_type", ""),
                                       _items_from_form(request.form))
            flash("Meal saved.", "success")
            return redirect(url_for("nutrition.meal_detail", meal_id=meal_id))
        except ValueError as e:
            flash(str(e), "error")
    day = request.form.get("meal_date") if request.method == "POST" and request.form.get("meal_date") else _selected_day()
    data = meal.daily_summary(p, uid, day)
    target = goal.active_goal(p, uid, "daily_calories", day)
    comparison = meal.compare_with_goal(data["total_calories"], target["target_value"]) if target else None
    return render_template("nutrition.html", day=day, data=data, foods=meal.foods(p),
                           meal_types=meal.MEAL_TYPES, comparison=comparison, goal_set=bool(target))


@nutrition_bp.route("/nutrition/<int:meal_id>")
@login_required
def meal_detail(meal_id):
    p = current_app.config["DATABASE"]
    uid = session["user_id"]
    item = meal.get_meal(p, uid, meal_id)
    if not item:
        abort(404)
    return render_template("meal_detail.html", meal=item, foods=meal.foods(p))


@nutrition_bp.route("/nutrition/<int:meal_id>/items", methods=["POST"])
@login_required
def add_item(meal_id):
    p = current_app.config["DATABASE"]
    uid = session["user_id"]
    if not meal.get_meal(p, uid, meal_id):
        abort(404)
    try:
        meal.add_item(p, uid, meal_id, _int(request.form.get("food_id")), request.form.get("quantity"))
        flash("Food item added. Meal total updated.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("nutrition.meal_detail", meal_id=meal_id))


@nutrition_bp.route("/nutrition/items/<int:item_id>/update", methods=["POST"])
@login_required
def update_item(item_id):
    p = current_app.config["DATABASE"]
    uid = session["user_id"]
    meal_id = meal.meal_id_for_item(p, uid, item_id)
    if meal_id is None:
        abort(404)
    try:
        meal.update_item_quantity(p, uid, item_id, request.form.get("quantity"))
        flash("Quantity updated. Meal total recalculated.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("nutrition.meal_detail", meal_id=meal_id))


@nutrition_bp.route("/nutrition/items/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    p = current_app.config["DATABASE"]
    uid = session["user_id"]
    meal_id = meal.meal_id_for_item(p, uid, item_id)
    if meal_id is None:
        abort(404)
    try:
        meal.remove_item(p, uid, item_id)
        flash("Food item removed.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("nutrition.meal_detail", meal_id=meal_id))


@nutrition_bp.route("/nutrition/<int:meal_id>/delete", methods=["POST"])
@login_required
def delete_meal(meal_id):
    if not meal.delete_meal(current_app.config["DATABASE"], session["user_id"], meal_id):
        abort(404)
    flash("Meal deleted.", "success")
    return redirect(url_for("nutrition.summary"))
