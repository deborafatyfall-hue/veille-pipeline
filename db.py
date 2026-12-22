import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "veille.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    source TEXT,
    published_at TEXT,
    collected_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    used INTEGER NOT NULL DEFAULT 0 CHECK (used IN (0, 1))
);
"""


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    try:
        with conn:
            conn.execute(SCHEMA)
    finally:
        conn.close()


def save_articles(articles):
    if not articles:
        return 0

    sql = """
    INSERT OR IGNORE INTO articles (title, url, source, published_at)
    VALUES (?, ?, ?, ?)
    """
    rows = [
        (
            a["title"],
            a["url"],
            a.get("source"),
            a.get("published_at") or None,
        )
        for a in articles
    ]

    conn = get_connection()
    try:
        before = conn.total_changes
        with conn:
            conn.executemany(sql, rows)
        return conn.total_changes - before
    finally:
        conn.close()
