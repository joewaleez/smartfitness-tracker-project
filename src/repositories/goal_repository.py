from src.repositories.base import BaseRepository


class GoalRepository(BaseRepository):
    def add(self, uid, kind, value, start, end):
        with self._db() as db:
            db.execute("INSERT INTO fitness_goals(user_id,goal_type,target_value,start_date,end_date) VALUES(?,?,?,?,?)",
                       (uid, kind, value, start, end))

    def list_for_user(self, uid):
        with self._db() as db:
            return self._rows(db.execute("SELECT * FROM fitness_goals WHERE user_id=? ORDER BY goal_id DESC", (uid,)))

    def active(self, uid, kind, day):
        with self._db() as db:
            return self._one(db.execute(
                """SELECT * FROM fitness_goals WHERE user_id=? AND goal_type=? AND start_date<=?
                   AND (end_date IS NULL OR end_date>=?) ORDER BY start_date DESC, goal_id DESC LIMIT 1""",
                (uid, kind, day, day)).fetchone())

    def start_date(self, uid, goal_id):
        with self._db() as db:
            row = db.execute("SELECT start_date FROM fitness_goals WHERE goal_id=? AND user_id=?",
                             (goal_id, uid)).fetchone()
            return row["start_date"] if row else None

    def update(self, uid, goal_id, value, end):
        with self._db() as db:
            db.execute("UPDATE fitness_goals SET target_value=?, end_date=? WHERE goal_id=? AND user_id=?",
                       (value, end, goal_id, uid))
