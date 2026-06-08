"""
核心业务逻辑层
负责查询、过滤、组合数据
"""

from typing import List, Optional, Dict, Any
from app.db import crud
from app.utils.tag_parser import parse_tags, clean_category


def search_voices(
    category: Optional[str] = None,
    tags: Optional[str] = None,
    match: str = "any",
    limit: int = 20,
    offset: int = 0,
) -> Dict[str, Any]:
    """
    查询语音列表（核心业务逻辑）
    - category 筛选
    - tags 筛选（any / all）
    - 去重 voice_id
    - 分页支持
    - 组合查询
    """
    # 解析标签
    tag_list = parse_tags(tags) if tags else None
    # 清洗分类（与存储时保持一致）
    clean_cat = clean_category(category) if category else None

    # 限制分页大小
    from app.core.config import MAX_LIMIT
    if limit > MAX_LIMIT:
        limit = MAX_LIMIT
    if limit < 1:
        limit = 1
    if offset < 0:
        offset = 0

    items, total = crud.query_voices(
        category=clean_cat,
        tags=tag_list,
        match=match,
        limit=limit,
        offset=offset,
    )

    return {
        "total": total,
        "items": items,
        "limit": limit,
        "offset": offset,
    }


def get_voice_detail(voice_id: int) -> Optional[Dict[str, Any]]:
    """获取单条语音详情"""
    return crud.get_voice_by_id(voice_id)


def get_all_ids() -> List[int]:
    """获取所有语音 ID"""
    return crud.get_all_voice_ids()


def batch_get_voices(ids: List[int]) -> List[Dict[str, Any]]:
    """批量获取语音"""
    return crud.get_voices_by_ids(ids)


def create_voice_entry(
    category: str,
    file_path: str,
    tags_str: str,
) -> int:
    """创建语音条目"""
    tag_list = parse_tags(tags_str)
    clean_cat = clean_category(category)
    return crud.create_voice(
        category=clean_cat,
        file_path=file_path,
        tags=tag_list,
    )


def update_voice_entry(
    voice_id: int,
    category: Optional[str] = None,
    file_path: Optional[str] = None,
    tags_str: Optional[str] = None,
) -> bool:
    """更新语音条目"""
    tag_list = parse_tags(tags_str) if tags_str is not None else None
    clean_cat = clean_category(category) if category is not None else None
    return crud.update_voice(
        voice_id=voice_id,
        category=clean_cat,
        file_path=file_path,
        tags=tag_list,
    )


def delete_voice_entry(voice_id: int) -> Optional[str]:
    """删除语音条目，返回文件路径"""
    return crud.delete_voice(voice_id)