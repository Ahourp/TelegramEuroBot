from database import get_db


class AdminService:

    @staticmethod
    def is_admin(telegram_id: int) -> bool:
        conn = get_db()
        row = conn.execute(
            "SELECT id FROM admins WHERE telegram_id=?", (telegram_id,)
        ).fetchone()
        conn.close()
        return row is not None

    @staticmethod
    def count_admins() -> int:
        conn = get_db()
        row = conn.execute("SELECT COUNT(*) as c FROM admins").fetchone()
        conn.close()
        return row["c"] if row else 0

    @staticmethod
    def add_admin(telegram_id: int, full_name: str = ""):
        conn = get_db()
        conn.execute(
            "INSERT OR IGNORE INTO admins(telegram_id, full_name) VALUES(?, ?)",
            (telegram_id, full_name)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def get_all_admins():
        conn = get_db()
        rows = conn.execute("SELECT * FROM admins").fetchall()
        conn.close()
        return rows

    @staticmethod
    def remove_admin(telegram_id: int):
        conn = get_db()
        conn.execute("DELETE FROM admins WHERE telegram_id=?", (telegram_id,))
        conn.commit()
        conn.close()
