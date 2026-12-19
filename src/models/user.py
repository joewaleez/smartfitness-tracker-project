import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from src.models.adapters import get_hasher
from src.repositories import UserRepository
from src.repositories.base import DuplicateRecordError

RESET_TOKEN_MINUTES = 30
TIME_FMT = "%Y-%m-%dT%H:%M:%S"


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class User:
    @staticmethod
    def register(path, name, email, password):
        if not name.strip() or len(name) > 100:
            raise ValueError("Enter a valid name (maximum 100 characters).")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Enter a valid email address.")
        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters.")
        try:
            return UserRepository(path).create(name.strip(), email.strip().lower(), get_hasher().hash(password))
        except DuplicateRecordError:
            raise ValueError("This email is already registered.")

    @staticmethod
    def authenticate(path, email, password):
        row = UserRepository(path).get_by_email(email.strip().lower())
        if row and get_hasher().verify(row["password_hash"], password):
            return row
        return None

    @staticmethod
    def get(path, user_id):
        return UserRepository(path).get_public(user_id)

    @staticmethod
    def update(path, user_id, name, dob, height, units):
        if not name.strip() or len(name) > 100:
            raise ValueError("Enter a valid name.")
        if height not in (None, "") and float(height) <= 0:
            raise ValueError("Height must be positive.")
        if units not in ("metric", "imperial"):
            raise ValueError("Invalid measurement unit.")
        UserRepository(path).update_profile(user_id, name.strip(), dob or None, float(height) if height else None, units)

    @staticmethod
    def bmi(path, user_id):
        """BMI = latest weight (kg) / height (m)^2. Returns None when height or weight is missing."""
        repo = UserRepository(path)
        height, weight = repo.height_cm(user_id), repo.latest_weight_kg(user_id)
        if not height or not weight:
            return None
        return round(weight / ((height / 100) ** 2), 1)

    # ---- Password reset (FR-05) ----
    @staticmethod
    def request_reset(path, email):
        """Create a one-time reset token for a registered email (None when no account matches).

        Only the SHA-256 hash is stored, and the caller must never reveal which case happened.
        """
        repo = UserRepository(path)
        uid = repo.find_id_by_email(email.strip().lower())
        if uid is None:
            return None
        token = secrets.token_urlsafe(32)
        expires = (_utc_now() + timedelta(minutes=RESET_TOKEN_MINUTES)).strftime(TIME_FMT)
        repo.replace_reset_token(uid, _hash_token(token), expires)
        return token

    @staticmethod
    def reset_password(path, token, new_password):
        if len(new_password) < 8:
            raise ValueError("Password must contain at least 8 characters.")
        repo = UserRepository(path)
        row = repo.get_reset_token(_hash_token(token))
        if not row or row["used"] or row["expires_at"] < _utc_now().strftime(TIME_FMT):
            raise ValueError("This reset link is invalid or has expired. Request a new one.")
        repo.set_password_and_close_tokens(row["user_id"], get_hasher().hash(new_password))
