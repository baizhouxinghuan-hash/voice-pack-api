"""
FastAPI 应用入口
Voice Pack API - 语音表情包系统
"""

import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

from app.core.config import BASE_DIR, STORAGE_DIR
from app.core.cors import setup_cors
from app.db.database import init_db
from app.api.voice_api import router as voice_router
from app.api.admin_api import router as admin_router

# ============================================================
# 创建 FastAPI 应用
# ============================================================
app = FastAPI(
    title="Voice Pack API",
    description="语音表情包系统 - REST API + Web 管理后台",
    version="1.0.0",
)

# ============================================================
# 配置 CORS
# ============================================================
setup_cors(app)

# ============================================================
# 注册 API 路由
# ============================================================
app.include_router(voice_router)
app.include_router(admin_router)

# ============================================================
# 挂载静态文件
# ============================================================

# 挂载 storage/voices 目录，用于访问音频文件
os.makedirs(STORAGE_DIR, exist_ok=True)
app.mount("/storage", StaticFiles(directory=os.path.join(BASE_DIR, "storage")), name="storage")

# 挂载 web/static 目录，用于访问 CSS/JS
web_static_dir = os.path.join(BASE_DIR, "app", "web", "static")
os.makedirs(web_static_dir, exist_ok=True)
app.mount("/web/static", StaticFiles(directory=web_static_dir), name="web_static")

# ============================================================
# Jinja2 模板配置
# ============================================================
templates_dir = os.path.join(BASE_DIR, "app", "web", "templates")
templates = Jinja2Templates(directory=templates_dir)

# ============================================================
# Web 管理后台路由
# ============================================================

@app.get("/web", response_class=HTMLResponse, tags=["Web Admin"])
async def web_index(request: Request):
    """后台首页 - 语音列表"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/web/add", response_class=HTMLResponse, tags=["Web Admin"])
async def web_add(request: Request):
    """添加语音页面"""
    return templates.TemplateResponse("add.html", {"request": request})


@app.get("/web/edit/{voice_id}", response_class=HTMLResponse, tags=["Web Admin"])
async def web_edit(request: Request, voice_id: int):
    """编辑语音页面"""
    return templates.TemplateResponse(
        "edit.html",
        {"request": request, "voice_id": voice_id},
    )


# ============================================================
# 根路径重定向
# ============================================================

@app.get("/", tags=["Root"])
async def root():
    """根路径 - 重定向到管理后台"""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/web")


# ============================================================
# 启动事件
# ============================================================

@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    init_db()
    print("✅ Voice Pack API 启动成功！")
    print(f"   📋 Web 管理后台: http://localhost:3201/web")
    print(f"   📖 API 文档: http://localhost:3201/docs")
    print(f"   🎵 API 接口: http://localhost:3201/api/voices")
