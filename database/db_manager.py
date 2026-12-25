
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "researchpilot.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS research_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                papers_found INTEGER DEFAULT 0,
                success INTEGER DEFAULT 0,
                retries INTEGER DEFAULT 0,
                reflection_passed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                result_json TEXT
            )
        """)

        conn.commit()
