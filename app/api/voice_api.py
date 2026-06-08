"""
对外 REST API - 语音检索服务
"""

from typing import Optional
from fastapi import APIRouter, Query
from app.core.response import success, error, not_found
from app.db.models import BatchQueryRequest
from app.services import voice_service

router = APIRouter(prefix="/api", tags=["Voice API"])


@router.get("/voices")
async def get_voices(
    category: Optional[str] = Query(default=None, description="分类筛选"),
    tags: Optional[str] = Query(default=None, description="标签筛选，逗号分隔"),
    match: str = Query(default="any", description="匹配模式: any / all"),
    limit: int = Query(default=20, ge=1, le=100, description="每页数量"),
    offset: int = Query(default=0, ge=0, description="偏移量"),
):
    """
    查询语音列表（核心接口）
    支持 category + tags 多维检索
    """
    result = voice_service.search_voices(
        category=category,
        tags=tags,
        match=match,
        limit=limit,
        offset=offset,
    )
    return success(data=result)


@router.get("/voice/{voice_id}")
async def get_voice(voice_id: int):
    """按 ID 获取单条语音"""
    voice = voice_service.get_voice_detail(voice_id)
    if not voice:
        return not_found(msg=f"语音 ID={voice_id} 不存在")
    return success(data=voice)


@router.get("/voices/ids")
async def get_voice_ids():
    """获取所有语音 ID 列表"""
    ids = voice_service.get_all_ids()
    return success(data={"ids": ids})


@router.post("/voices/batch")
async def batch_get_voices(req: BatchQueryRequest):
    """批量查询语音"""
    if not req.ids:
        return error(msg="ids 不能为空", code=400)

    voices = voice_service.batch_get_voices(req.ids)
    return success(data=voices)