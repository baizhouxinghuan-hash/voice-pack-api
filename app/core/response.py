"""
API 统一返回格式模块
"""

from typing import Any, Optional


def success(data: Any = None, msg: str = "ok") -> dict:
    """成功响应"""
    return {
        "code": 200,
        "msg": msg,
        "data": data,
    }


def error(msg: str = "error", code: int = 400, data: Any = None) -> dict:
    """错误响应"""
    return {
        "code": code,
        "msg": msg,
        "data": data,
    }


def not_found(msg: str = "资源不存在") -> dict:
    """404 响应"""
    return error(msg=msg, code=404)


def bad_request(msg: str = "请求参数错误") -> dict:
    """400 响应"""
    return error(msg=msg, code=400)