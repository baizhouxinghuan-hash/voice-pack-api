"""
数据库操作封装（增删改查）
"""

import os
from typing import List, Optional, Tuple
from app.db.database import get_connection
from app.core.config import BASE_URL


def _build_file_url(file_path: str) -> str:
    """根据文件路径构建可访问的 URL"""
    relative = file_path.replace("\\", "/")
    if relative.startswith("storage/"):
        return f"{BASE_URL.rstrip('/')}/{relative}"
    return f"{BASE_URL.rstrip('/')}/{relative}"


def _get_tags_for_voice(voice_id: int, conn) -> List[str]:
    """获取指定语音的所有标签"""
    cursor = conn.cursor()
    cursor.execute("SELECT tag FROM voice_tags WHERE voice_id = ?", (voice_id,))
    return [row["tag"] for row in cursor.fetchall()]


def create_voice(category: str, file_path: str, tags: List[str]) -> int:
    """创建语音记录，返回 voice_id"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO voices (category, file_path) VALUES (?, ?)",
            (category, file_path),
        )
        voice_id = cursor.lastrowid

        for tag in tags:
            if tag:
                cursor.execute(
                    "INSERT INTO voice_tags (voice_id, tag) VALUES (?, ?)",
                    (voice_id, tag),
                )

        conn.commit()
        return voice_id
    finally:
        conn.close()


def update_voice(
    voice_id: int,
    category: Optional[str] = None,
    file_path: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> bool:
    """更新语音记录，返回是否成功"""
    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM voices WHERE id = ?", (voice_id,))
        if not cursor.fetchone():
            return False

        if category is not None:
            cursor.execute(
                "UPDATE voices SET category = ? WHERE id = ?", (category, voice_id)
            )

        if file_path is not None:
            cursor.execute(
                "UPDATE voices SET file_path = ? WHERE id = ?", (file_path, voice_id)
            )

        if tags is not None:
            cursor.execute("DELETE FROM voice_tags WHERE voice_id = ?", (voice_id,))
            for tag in tags:
                if tag:
                    cursor.execute(
                        "INSERT INTO voice_tags (voice_id, tag) VALUES (?, ?)",
                        (voice_id, tag),
                    )

        conn.commit()
        return True
    finally:
        conn.close()


def delete_voice(voice_id: int) -> Optional[str]:
    """删除语音记录，返回被删除文件的路径"""
    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("SELECT file_path FROM voices WHERE id = ?", (voice_id,))
        row = cursor.fetchone()
        if not row:
            return None

        file_path = row["file_path"]

        cursor.execute("DELETE FROM voice_tags WHERE voice_id = ?", (voice_id,))
        cursor.execute("DELETE FROM voices WHERE id = ?", (voice_id,))

        conn.commit()
        return file_path
    finally:
        conn.close()


def get_voice_by_id(voice_id: int) -> Optional[dict]:
    """根据 ID 获取单条语音"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM voices WHERE id = ?", (voice_id,))
        row = cursor.fetchone()
        if not row:
            return None

        tags = _get_tags_for_voice(voice_id, conn)
        return {
            "id": row["id"],
            "category": row["category"],
            "tags": tags,
            "file_url": _build_file_url(row["file_path"]),
            "file_path": row["file_path"],
            "created_at": row["created_at"],
        }
    finally:
        conn.close()


def query_voices(
    category: Optional[str] = None,
    tags: Optional[List[str]] = None,
    match: str = "any",
    limit: int = 20,
    offset: int = 0,
) -> Tuple[List[dict], int]:
    """
    多条件查询语音列表
    - category: 分类筛选
    - tags: 标签筛选
    - match: "any" 或 "all"
    - 返回 (items, total)
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()

        # 构建查询条件
        conditions = []
        params = []

        if category:
            conditions.append("v.category = ?")
            params.append(category)

        # 标签筛选
        if tags and len(tags) > 0:
            if match == "all":
                # ALL 模式：voice 必须包含所有指定标签
                conditions.append(
                    f"v.id IN ("
                    f"  SELECT voice_id FROM voice_tags "
                    f"  WHERE tag IN ({','.join(['?'] * len(tags))}) "
                    f"  GROUP BY voice_id HAVING COUNT(DISTINCT tag) = ?"
                    f")"
                )
                params.extend(tags)
                params.append(len(tags))
            else:
                # ANY 模式（默认）：voice 包含任意一个指定标签
                conditions.append(
                    f"v.id IN ("
                    f"  SELECT DISTINCT voice_id FROM voice_tags "
                    f"  WHERE tag IN ({','.join(['?'] * len(tags))})"
                    f")"
                )
                params.extend(tags)

        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)

        # 查询总数
        count_sql = f"SELECT COUNT(DISTINCT v.id) as total FROM voices v {where_clause}"
        cursor.execute(count_sql, params)
        total = cursor.fetchone()["total"]

        # 查询数据
        data_sql = f"""
            SELECT DISTINCT v.* FROM voices v
            {where_clause}
            ORDER BY v.id DESC
            LIMIT ? OFFSET ?
        """
        cursor.execute(data_sql, params + [limit, offset])
        rows = cursor.fetchall()

        items = []
        for row in rows:
            voice_tags = _get_tags_for_voice(row["id"], conn)
            items.append({
                "id": row["id"],
                "category": row["category"],
                "tags": voice_tags,
                "file_url": _build_file_url(row["file_path"]),
                "file_path": row["file_path"],
                "created_at": row["created_at"],
            })

        return items, total
    finally:
        conn.close()


def get_all_voice_ids() -> List[int]:
    """获取所有语音 ID 列表"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM voices ORDER BY id ASC")
        return [row["id"] for row in cursor.fetchall()]
    finally:
        conn.close()


def get_voices_by_ids(ids: List[int]) -> List[dict]:
    """批量查询语音"""
    if not ids:
        return []

    conn = get_connection()
    try:
        cursor = conn.cursor()
        placeholders = ",".join(["?"] * len(ids))
        cursor.execute(
            f"SELECT * FROM voices WHERE id IN ({placeholders}) ORDER BY id ASC",
            ids,
        )
        rows = cursor.fetchall()

        items = []
        for row in rows:
            voice_tags = _get_tags_for_voice(row["id"], conn)
            items.append({
                "id": row["id"],
                "category": row["category"],
                "tags": voice_tags,
                "file_url": _build_file_url(row["file_path"]),
                "file_path": row["file_path"],
                "created_at": row["created_at"],
            })
        return items
    finally:
        conn.close()