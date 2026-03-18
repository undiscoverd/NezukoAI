import sqlite3
from datetime import datetime


class Memory:
    def __init__(self, db_path="memory.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            user_input TEXT,
            response TEXT
        )
        """)

        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS user_profile (
            key TEXT PRIMARY KEY,
            value TEXT
        )
        """)
        self.conn.commit()

    def store_conversation(self, user_input, response):
        self.conn.execute(
            "INSERT INTO conversations (timestamp, user_input, response) VALUES (?, ?, ?)",
            (datetime.now().isoformat(), user_input, response)
        )
        self.conn.commit()

    def get_recent_conversations(self, limit=5):
        cursor = self.conn.execute("""
            SELECT user_input, response
            FROM conversations
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        return cursor.fetchall()

    def set_user_info(self, key, value):
        self.conn.execute("""
            INSERT OR REPLACE INTO user_profile (key, value)
            VALUES (?, ?)
        """, (key, value))
        self.conn.commit()

    def get_user_info(self):
        cursor = self.conn.execute("SELECT key, value FROM user_profile")
        return dict(cursor.fetchall())
