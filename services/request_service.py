from database import get_db


class RequestService:

    @staticmethod
    def get_request(request_id: int):
        conn = get_db()
        row = conn.execute(
            "SELECT * FROM requests WHERE id=?",
            (request_id,)
        ).fetchone()
        conn.close()
        return row

    @staticmethod
    def get_pending_requests(offer_id: int):
        conn = get_db()
        rows = conn.execute(
            "SELECT * FROM requests WHERE offer_id=? AND status='pending'",
            (offer_id,)
        ).fetchall()
        conn.close()
        return rows
