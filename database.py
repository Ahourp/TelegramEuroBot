"""
Database Layer
Euro Exchange Bot
"""

import sqlite3

from config import DB_FILE


def get_db():

    conn = sqlite3.connect(
        DB_FILE,
        timeout=30,
        check_same_thread=False
    )

    conn.row_factory = sqlite3.Row

    # Foreign Keys
    conn.execute(
        "PRAGMA foreign_keys = ON"
    )

    # Better concurrency
    conn.execute(
        "PRAGMA journal_mode = WAL"
    )

    # Better performance
    conn.execute(
        "PRAGMA synchronous = NORMAL"
    )

    conn.execute(
        "PRAGMA temp_store = MEMORY"
    )

    return conn


def execute(
    query,
    params=()
):

    conn = get_db()

    cur = conn.cursor()

    cur.execute(
        query,
        params
    )

    conn.commit()

    conn.close()


def fetchone(
    query,
    params=()
):

    conn = get_db()

    row = conn.execute(
        query,
        params
    ).fetchone()

    conn.close()

    return row


def fetchall(
    query,
    params=()
):

    conn = get_db()

    rows = conn.execute(
        query,
        params
    ).fetchall()

    conn.close()

    return rows