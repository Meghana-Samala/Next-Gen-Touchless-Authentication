# db_init.py -- run once to create tables (optional)
import sqlite3

DB_FILE = "users.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            secret TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS pending_reg (
            token TEXT PRIMARY KEY,
            email TEXT NOT NULL,
            secret TEXT NOT NULL,
            ts INTEGER NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS recovery_tokens (
            token TEXT PRIMARY KEY,
            email TEXT NOT NULL,
            ts INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("Database initialized:", DB_FILE)

if __name__ == "__main__":
    init_db()
