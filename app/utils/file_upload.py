"""
文件上传与保存逻辑
"""

import os
import uuid
import shutil
from typing import Optional
from fastapi import UploadFile
from app.core.config import STORAGE_DIR, ALLOWED_AUDIO_EXTENSIONS, MAX_UPLOAD_SIZE


def get_file_extension(filename: str) -> str:
    """获取文件扩展名（小写）"""
    return os.path.splitext(filename)[1].lower()


def is_allowed_audio(filename: str) -> bool:
    """检查是否为允许的音频格式"""
    ext = get_file_extension(filename)
    return ext in ALLOWED_AUDIO_EXTENSIONS


def generate_filename(original_filename: str) -> str:
    """使用 UUID 生成唯一文件名，保留原始扩展名"""
    ext = get_file_extension(original_filename)
    return f"{uuid.uuid4().hex}{ext}"


async def save_upload_file(upload_file: UploadFile) -> Optional[str]:
    """
    保存上传的音频文件
    返回: 相对于项目根目录的文件路径 (如 storage/voices/xxx.mp3)
    失败返回 None
    """
    if not upload_file.filename:
        return None

    if not is_allowed_audio(upload_file.filename):
        return None

    # 确保存储目录存在
    os.makedirs(STORAGE_DIR, exist_ok=True)

    # 生成唯一文件名
    filename = generate_filename(upload_file.filename)
    file_path = os.path.join(STORAGE_DIR, filename)

    # 保存文件
    try:
        contents = await upload_file.read()
        if len(contents) > MAX_UPLOAD_SIZE:
            return None

        with open(file_path, "wb") as f:
            f.write(contents)

        # 返回相对路径
        return f"storage/voices/{filename}"
    except Exception:
        return None


def delete_voice_file(file_path: str) -> bool:
    """
    删除本地音频文件
    file_path: 相对于项目根目录的路径
    """
    try:
        # 构建绝对路径
        from app.core.config import BASE_DIR
        abs_path = os.path.join(BASE_DIR, file_path)
        if os.path.exists(abs_path):
            os.remove(abs_path)
            return True
        return False
    except Exception:
        return False