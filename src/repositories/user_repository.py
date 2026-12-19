import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from werkzeug.security import generate_password_hash, check_password_hash
from src.repositories.database_repository import get_db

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
        with get_db(path) as db:
            try:
                cur = db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                                 (name.strip(), email.strip().lower(), generate_password_hash(password)))
                return cur.lastrowid
            except Exception as e:
                if "UNIQUE" in str(e):
                    raise ValueError("This email is already registered.")
                raise

    @staticmethod
    def authenticate(path, email, password):
        with get_db(path) as db:
            row = db.execute("SELECT * FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
            if row and check_password_hash(row["password_hash"], password):
                return dict(row)
        return None

    @staticmethod
    def get(path, user_id):
        with get_db(path) as db:
            row = db.execute("SELECT user_id,name,email,date_of_birth,height_cm,preferred_units FROM users WHERE user_id=?",
                             (user_id,)).fetchone()
            return dict(row) if row else None

    @staticmethod
    def update(path, user_id, name, dob, height, units):
        if not name.strip() or len(name) > 100:
            raise ValueError("Enter a valid name.")
        if height not in (None, "") and float(height) <= 0:
            raise ValueError("Height must be positive.")
        if units not in ("metric", "imperial"):
            raise ValueError("Invalid measurement unit.")
        with get_db(path) as db:
            db.execute("UPDATE users SET name=?,date_of_birth=?,height_cm=?,preferred_units=? WHERE user_id=?",
                       (name.strip(), dob or None, float(height) if height else None, units, user_id))

    @staticmethod
    def bmi(path, user_id):
        """BMI = latest weight (kg) / height (m)^2. Returns None when height or weight is missing."""
        with get_db(path) as db:
            h = db.execute("SELECT height_cm FROM users WHERE user_id=?", (user_id,)).fetchone()
            w = db.execute("SELECT weight_kg FROM weight_records WHERE user_id=? "
                           "ORDER BY record_date DESC, record_id DESC LIMIT 1", (user_id,)).fetchone()
        if not h or not h["height_cm"] or not w:
            return None
        return round(w["weight_kg"] / ((h["height_cm"] / 100) ** 2), 1)

    # ---- Password reset (FR-05) ----
    @staticmethod
    def request_reset(path, email):
        """Create a one-time reset token for a registered email.

        Returns the plain token, or None when no account matches. Only the SHA-256 hash is stored,
        and the caller must never reveal which case happened.
        """
        with get_db(path) as db:
            row = db.execute("SELECT user_id FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
            if not row:
                return None
            db.execute("UPDATE password_reset_tokens SET used=1 WHERE user_id=? AND used=0", (row["user_id"],))
            token = secrets.token_urlsafe(32)
            expires = (_utc_now() + timedelta(minutes=RESET_TOKEN_MINUTES)).strftime(TIME_FMT)
            db.execute("INSERT INTO password_reset_tokens(user_id,token_hash,expires_at,used) VALUES(?,?,?,0)",
                       (row["user_id"], _hash_token(token), expires))
            return token

    @staticmethod
    def reset_password(path, token, new_password):
        if len(new_password) < 8:
            raise ValueError("Password must contain at least 8 characters.")
        with get_db(path) as db:
            row = db.execute("SELECT token_id,user_id,expires_at,used FROM password_reset_tokens WHERE token_hash=?",
                             (_hash_token(token),)).fetchone()
            if not row or row["used"] or row["expires_at"] < _utc_now().strftime(TIME_FMT):
                raise ValueError("This reset link is invalid or has expired. Request a new one.")
            db.execute("UPDATE users SET password_hash=? WHERE user_id=?",
                       (generate_password_hash(new_password), row["user_id"]))
            db.execute("UPDATE password_reset_tokens SET used=1 WHERE user_id=?", (row["user_id"],))
