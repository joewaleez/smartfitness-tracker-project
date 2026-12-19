from src.repositories.base import BaseRepository, DuplicateRecordError, IntegrityError


class UserRepository(BaseRepository):
    def create(self, name, email, password_hash):
        with self._db() as db:
            try:
                return db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                                  (name, email, password_hash)).lastrowid
            except IntegrityError as e:
                if "UNIQUE" in str(e):
                    raise DuplicateRecordError(email)
                raise

    def get_by_email(self, email):
        with self._db() as db:
            return self._one(db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone())

    def get_public(self, user_id):
        with self._db() as db:
            return self._one(db.execute(
                "SELECT user_id,name,email,date_of_birth,height_cm,preferred_units FROM users WHERE user_id=?",
                (user_id,)).fetchone())

    def update_profile(self, user_id, name, dob, height_cm, units):
        with self._db() as db:
            db.execute("UPDATE users SET name=?,date_of_birth=?,height_cm=?,preferred_units=? WHERE user_id=?",
                       (name, dob, height_cm, units, user_id))

    def height_cm(self, user_id):
        with self._db() as db:
            row = db.execute("SELECT height_cm FROM users WHERE user_id=?", (user_id,)).fetchone()
            return row["height_cm"] if row else None

    def latest_weight_kg(self, user_id):
        with self._db() as db:
            row = db.execute("SELECT weight_kg FROM weight_records WHERE user_id=? "
                             "ORDER BY record_date DESC, record_id DESC LIMIT 1", (user_id,)).fetchone()
            return row["weight_kg"] if row else None

    # ---- password reset tokens ----
    def find_id_by_email(self, email):
        with self._db() as db:
            row = db.execute("SELECT user_id FROM users WHERE email=?", (email,)).fetchone()
            return row["user_id"] if row else None

    def replace_reset_token(self, user_id, token_hash, expires_at):
        """Invalidate open tokens and store the new one in a single transaction."""
        with self._db() as db:
            db.execute("UPDATE password_reset_tokens SET used=1 WHERE user_id=? AND used=0", (user_id,))
            db.execute("INSERT INTO password_reset_tokens(user_id,token_hash,expires_at,used) VALUES(?,?,?,0)",
                       (user_id, token_hash, expires_at))

    def get_reset_token(self, token_hash):
        with self._db() as db:
            return self._one(db.execute(
                "SELECT token_id,user_id,expires_at,used FROM password_reset_tokens WHERE token_hash=?",
                (token_hash,)).fetchone())

    def set_password_and_close_tokens(self, user_id, password_hash):
        with self._db() as db:
            db.execute("UPDATE users SET password_hash=? WHERE user_id=?", (password_hash, user_id))
            db.execute("UPDATE password_reset_tokens SET used=1 WHERE user_id=?", (user_id,))
