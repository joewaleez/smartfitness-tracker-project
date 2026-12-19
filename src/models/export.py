"""Model facade for personal data export."""
from src.repositories.export_repository import ExportRepository

_repository = ExportRepository()

def export_sections(path, user_id):
    return _repository.sections_for_user(path, user_id)
