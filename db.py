import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "english_learning.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL UNIQUE,
            meaning TEXT NOT NULL,
            example TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word_id INTEGER NOT NULL,
            study_date TEXT NOT NULL,
            mastery_level INTEGER NOT NULL CHECK (mastery_level BETWEEN 1 AND 5),
            note TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (word_id) REFERENCES words(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def query(sql, params=None):
    conn = get_connection()
    cursor = conn.cursor()

    if params is None:
        params = ()

    cursor.execute(sql, params)

    if sql.strip().upper().startswith("SELECT"):
        rows = cursor.fetchall()
        result = [dict(row) for row in rows]
    else:
        conn.commit()
        result = cursor.rowcount

    conn.close()
    return result


def execute(sql, params=None):
    conn = get_connection()
    cursor = conn.cursor()

    if params is None:
        params = ()

    cursor.execute(sql, params)
    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id


# 程序导入时自动建表
init_db()