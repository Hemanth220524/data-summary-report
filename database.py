import sqlite3
from datetime import datetime


def init_db():
    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        filename TEXT,
        total_rows INTEGER,
        total_columns INTEGER,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


def save_report(username, filename, rows, cols):
    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO reports (username, filename, total_rows, total_columns, created_at)
    VALUES (?, ?, ?, ?, ?)
    """, (username, filename, rows, cols,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()


def get_history(username):
    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT filename, total_rows, total_columns, created_at FROM reports WHERE username=? ORDER BY id DESC",
        (username,)
    )

    data = cursor.fetchall()
    conn.close()
    return data