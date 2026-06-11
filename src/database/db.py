"""
Módulo de Banco de Dados — SQLite
"""

import sqlite3
import json
import os
from datetime import datetime
from config import Config


def get_db_connection():
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Inicializa o banco de dados com as tabelas necessárias."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS briefings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            content_html TEXT NOT NULL,
            content_markdown TEXT NOT NULL,
            news_count INTEGER DEFAULT 0,
            reading_time_minutes INTEGER DEFAULT 4,
            sources_json TEXT DEFAULT '[]',
            topics_json TEXT DEFAULT '[]',
            generated_at TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS news_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            briefing_id INTEGER,
            title TEXT NOT NULL,
            source TEXT NOT NULL,
            url TEXT NOT NULL,
            published_at TEXT,
            raw_content TEXT,
            used_in_briefing INTEGER DEFAULT 0,
            fetched_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (briefing_id) REFERENCES briefings(id)
        );

        CREATE TABLE IF NOT EXISTS topics_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            count INTEGER DEFAULT 1,
            last_seen TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_briefings_date ON briefings(date);
        CREATE INDEX IF NOT EXISTS idx_news_briefing ON news_items(briefing_id);
        CREATE INDEX IF NOT EXISTS idx_topics_topic ON topics_stats(topic);
    """)

    conn.commit()
    conn.close()
    print("✅ Banco de dados inicializado.")


def save_briefing(date: str, title: str, content_html: str, content_markdown: str,
                  news_count: int, reading_time: int, sources: list, topics: list) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()

    generated_at = datetime.now().isoformat()

    cursor.execute("""
        INSERT OR REPLACE INTO briefings
        (date, title, content_html, content_markdown, news_count, reading_time_minutes,
         sources_json, topics_json, generated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (date, title, content_html, content_markdown, news_count, reading_time,
          json.dumps(sources), json.dumps(topics), generated_at))

    briefing_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return briefing_id


def save_news_items(briefing_id: int, items: list):
    conn = get_db_connection()
    cursor = conn.cursor()

    for item in items:
        cursor.execute("""
            INSERT INTO news_items
            (briefing_id, title, source, url, published_at, raw_content, used_in_briefing)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (briefing_id, item.get("title", ""), item.get("source", ""),
              item.get("url", ""), item.get("published_at", ""),
              item.get("summary", ""), 1 if item.get("used") else 0))

    conn.commit()
    conn.close()


def update_topics_stats(topics: list):
    conn = get_db_connection()
    cursor = conn.cursor()
    today = datetime.now().date().isoformat()

    for topic in topics:
        cursor.execute("SELECT id, count FROM topics_stats WHERE topic = ?", (topic,))
        row = cursor.fetchone()
        if row:
            cursor.execute("UPDATE topics_stats SET count = ?, last_seen = ? WHERE id = ?",
                           (row["count"] + 1, today, row["id"]))
        else:
            cursor.execute("INSERT INTO topics_stats (topic, count, last_seen) VALUES (?, 1, ?)",
                           (topic, today))

    conn.commit()
    conn.close()


def get_latest_briefing() -> dict | None:
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM briefings
        ORDER BY date DESC
        LIMIT 1
    """)
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def get_briefing_by_date(date: str) -> dict | None:
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM briefings WHERE date = ?", (date,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def get_briefing_history(limit: int = 30) -> list:
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, date, title, news_count, reading_time_minutes, topics_json, generated_at
        FROM briefings
        ORDER BY date DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(r) for r in rows]


def get_briefing_by_id(briefing_id: int) -> dict | None:
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM briefings WHERE id = ?", (briefing_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def get_topics_stats(limit: int = 20) -> list:
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT topic, count, last_seen
        FROM topics_stats
        ORDER BY count DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(r) for r in rows]


def search_briefings(query: str) -> list:
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, date, title, news_count, reading_time_minutes, generated_at
        FROM briefings
        WHERE content_markdown LIKE ? OR title LIKE ?
        ORDER BY date DESC
        LIMIT 20
    """, (f"%{query}%", f"%{query}%"))
    rows = cursor.fetchall()
    conn.close()

    return [dict(r) for r in rows]
