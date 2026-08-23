"""
database.py
-----------
This file handles everything related to storing events in SQLite.

Think of SQLite as "a database that lives in a single file on disk"
(no separate database server needed — perfect for a hackathon MVP).
"""

import sqlite3
from pathlib import Path

# The .db file will be created automatically the first time this runs.
DB_PATH = Path(__file__).parent.parent / "database" / "guardsoc.db"


def get_connection():
    """Open a connection to the SQLite database file."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    return conn


def init_db():
    """Create the events table if it doesn't already exist.
    Call this once when the server starts."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            source_ip TEXT NOT NULL,
            target TEXT NOT NULL,
            event_type TEXT NOT NULL,
            username TEXT,
            severity TEXT
        )
    """)
    conn.commit()
    conn.close()


def insert_event(event: dict):
    """Save one event (a dict) into the database."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO events (timestamp, source_ip, target, event_type, username, severity)
        VALUES (:timestamp, :source_ip, :target, :event_type, :username, :severity)
    """, event)
    conn.commit()
    conn.close()


def get_all_events():
    """Return every event, most recent first."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM events ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]
