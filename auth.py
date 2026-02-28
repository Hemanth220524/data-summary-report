import sqlite3
from datetime import datetime


def init_auth_db():
    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT UNIQUE,
        password TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


def register_user(username, email, password):
    try:
        conn = sqlite3.connect("reports.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO users (username, email, password, created_at)
        VALUES (?, ?, ?, ?)
        """, (username, email, password,
              datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

        conn.commit()
        conn.close()
        return "Registration Successful! Please Login."

    except:
        return "Username or Email already exists."


def login_user(username, password):
    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT username, email FROM users
    WHERE username=? AND password=?
    """, (username, password))

    user = cursor.fetchone()
    conn.close()

    if user:
        return user  # returns (username, email)

    return None