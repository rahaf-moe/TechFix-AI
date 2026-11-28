import os
import psycopg2
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is missing")

    return psycopg2.connect(
        DATABASE_URL,
        connect_timeout=10
    )


def init_db():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id SERIAL PRIMARY KEY,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        conn.commit()
    finally:
        conn.close()


def save_conversation(question, answer):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO conversations
                (question, answer, created_at)
                VALUES (%s, %s, %s)
            """, (question, answer, datetime.now()))
        conn.commit()
    finally:
        conn.close()


def get_conversations():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT * FROM conversations
                ORDER BY id DESC
            """)
            return cursor.fetchall()
    finally:
        conn.close()


init_db()