from datetime import date
from flask import Blueprint, current_app, session
from src.controllers.helpers import login_required
from src.models.export import export_sections
from src.adapters.csv_export_adapter import CsvExportAdapter

export_bp = Blueprint("export", __name__)

@export_bp.route("/export/data.csv")
@login_required
def export_data():
    sections = export_sections(current_app.config["DATABASE"], session["user_id"])
    filename = f"fitness-data-{date.today().isoformat()}.csv"
    return CsvExportAdapter().response(filename, sections)
