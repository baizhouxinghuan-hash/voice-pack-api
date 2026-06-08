"""
CORS 跨域配置模块
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def setup_cors(app: FastAPI) -> None:
    """配置 CORS 跨域支持"""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境建议限制具体域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )