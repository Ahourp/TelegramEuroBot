"""
Database Models
Euro Exchange Bot
"""

from database import get_db


def init_db():

    conn = get_db()
    cur = conn.cursor()

    cur.executescript(
        """
        ---------------------------------------------------
        -- ADMINS
        ---------------------------------------------------
        CREATE TABLE IF NOT EXISTS admins (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            telegram_id INTEGER UNIQUE NOT NULL,

            full_name TEXT,

            created_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP
        );

        ---------------------------------------------------
        -- SETTINGS
        ---------------------------------------------------
        CREATE TABLE IF NOT EXISTS settings (

            key TEXT PRIMARY KEY,

            value TEXT
        );

        ---------------------------------------------------
        -- OFFERS
        ---------------------------------------------------
        CREATE TABLE IF NOT EXISTS offers (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            offer_type TEXT NOT NULL,

            amount REAL NOT NULL,

            city TEXT NOT NULL,

            rate TEXT NOT NULL,

            status TEXT
            DEFAULT 'open',

            channel_chat_id TEXT,

            channel_message_id INTEGER,

            created_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP
        );

        ---------------------------------------------------
        -- REQUESTS
        ---------------------------------------------------
        CREATE TABLE IF NOT EXISTS requests (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            offer_id INTEGER NOT NULL,

            user_id INTEGER NOT NULL,

            username TEXT,

            full_name TEXT,

            amount REAL NOT NULL,

            city TEXT NOT NULL,

            status TEXT
            DEFAULT 'pending',

            created_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(offer_id)
            REFERENCES offers(id)
        );

        ---------------------------------------------------
        -- LOGS
        ---------------------------------------------------
        CREATE TABLE IF NOT EXISTS logs (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            admin_id INTEGER,

            action TEXT,

            details TEXT,

            created_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP
        );

        ---------------------------------------------------
        -- INDEXES
        ---------------------------------------------------
        CREATE INDEX IF NOT EXISTS idx_offer_status
        ON offers(status);

        CREATE INDEX IF NOT EXISTS idx_request_status
        ON requests(status);

        CREATE INDEX IF NOT EXISTS idx_request_offer
        ON requests(offer_id);

        CREATE INDEX IF NOT EXISTS idx_admin_telegram
        ON admins(telegram_id);

        """
    )

    conn.commit()
    conn.close()