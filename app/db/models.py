"""
数据表结构定义（Pydantic 模型）
用于请求/响应数据校验与序列化
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class VoiceCreate(BaseModel):
    """创建语音请求体"""
    category: str = Field(default="", description="分类名称")
    tags: Optional[str] = Field(default="", description="标签，逗号分隔")


class VoiceUpdate(BaseModel):
    """更新语音请求体"""
    category: Optional[str] = Field(default=None, description="分类名称")
    tags: Optional[str] = Field(default=None, description="标签，逗号分隔")


class VoiceResponse(BaseModel):
    """语音响应体"""
    id: int
    category: str
    tags: List[str] = Field(default_factory=list)
    file_url: str
    created_at: Optional[str] = None


class BatchQueryRequest(BaseModel):
    """批量查询请求体"""
    ids: List[int] = Field(..., description="语音ID列表")


class VoiceListResponse(BaseModel):
    """语音列表响应"""
    total: int
    items: List[VoiceResponse]
    limit: int
    offset: int