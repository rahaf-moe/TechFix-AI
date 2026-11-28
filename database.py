import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "conversations.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TEXT
            )
        """)


def save_conversation(question, answer):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO conversations
            (question, answer, created_at)
            VALUES (?, ?, ?)
        """, (question, answer, datetime.now().isoformat()))


def get_conversations():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute("""
            SELECT * FROM conversations
            ORDER BY id DESC
        """).fetchall()


init_db()