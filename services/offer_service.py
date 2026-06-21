from database import get_db


class OfferService:

    @staticmethod
    def create_offer(offer_type, amount, city, rate) -> int:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO offers(offer_type, amount, city, rate, status) VALUES(?, ?, ?, ?, 'open')",
            (offer_type, amount, city, rate)
        )
        offer_id = cur.lastrowid
        conn.commit()
        conn.close()
        return offer_id

    @staticmethod
    def get_offer(offer_id: int):
        conn = get_db()
        row = conn.execute("SELECT * FROM offers WHERE id=?", (offer_id,)).fetchone()
        conn.close()
        return row

    @staticmethod
    def get_open_offers():
        conn = get_db()
        rows = conn.execute(
            "SELECT * FROM offers WHERE status='open' ORDER BY created_at DESC"
        ).fetchall()
        conn.close()
        return rows

    @staticmethod
    def close_offer(offer_id: int):
        conn = get_db()
        conn.execute("UPDATE offers SET status='closed' WHERE id=?", (offer_id,))
        conn.commit()
        conn.close()
