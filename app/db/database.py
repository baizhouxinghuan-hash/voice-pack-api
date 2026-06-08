"""
SQLite 数据库连接与初始化模块
"""

import os
import sqlite3
from app.core.config import DB_PATH, DATA_DIR


def get_connection() -> sqlite3.Connection:
    """获取数据库连接"""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    """初始化数据库表结构"""
    conn = get_connection()
    cursor = conn.cursor()

    # 创建 voices 表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS voices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL DEFAULT '',
            file_path TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 创建 voice_tags 表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS voice_tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voice_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            FOREIGN KEY (voice_id) REFERENCES voices(id) ON DELETE CASCADE
        )
    """)

    # 创建索引以加速 tag 查询
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_voice_tags_tag
        ON voice_tags(tag)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_voice_tags_voice_id
        ON voice_tags(voice_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_voices_category
        ON voices(category)
    """)

    conn.commit()
    conn.close()