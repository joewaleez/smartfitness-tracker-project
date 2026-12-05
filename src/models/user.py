from werkzeug.security import generate_password_hash, check_password_hash
from src.models.database import get_db

class User:
    @staticmethod
    def register(path, name, email, password):
        if not name.strip() or len(name)>100: raise ValueError("Enter a valid name (maximum 100 characters).")
        if "@" not in email or "." not in email.split("@")[-1]: raise ValueError("Enter a valid email address.")
        if len(password)<8: raise ValueError("Password must contain at least 8 characters.")
        with get_db(path) as db:
            try:
                cur=db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                    (name.strip(), email.strip().lower(), generate_password_hash(password)))
                return cur.lastrowid
            except Exception as e:
                if "UNIQUE" in str(e): raise ValueError("This email is already registered.")
                raise
    @staticmethod
    def authenticate(path,email,password):
        with get_db(path) as db:
            row=db.execute("SELECT * FROM users WHERE email=?",(email.strip().lower(),)).fetchone()
            if row and check_password_hash(row["password_hash"],password): return dict(row)
        return None
    @staticmethod
    def get(path,user_id):
        with get_db(path) as db:
            row=db.execute("SELECT user_id,name,email,date_of_birth,height_cm,preferred_units FROM users WHERE user_id=?",(user_id,)).fetchone()
            return dict(row) if row else None
    @staticmethod
    def update(path,user_id,name,dob,height,units):
        if not name.strip() or len(name)>100: raise ValueError("Enter a valid name.")
        if height not in (None,"") and float(height)<=0: raise ValueError("Height must be positive.")
        if units not in ("metric","imperial"): raise ValueError("Invalid measurement unit.")
        with get_db(path) as db:
            db.execute("UPDATE users SET name=?,date_of_birth=?,height_cm=?,preferred_units=? WHERE user_id=?",
                (name.strip(),dob or None,float(height) if height else None,units,user_id))
