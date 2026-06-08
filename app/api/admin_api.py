"""
后台管理 API - 上传 / 编辑 / 删除语音
"""

from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form
from app.core.response import success, error, not_found, bad_request
from app.services import voice_service
from app.utils.file_upload import save_upload_file, delete_voice_file

router = APIRouter(prefix="/admin", tags=["Admin API"])


@router.post("/upload")
async def upload_voice(
    file: UploadFile = File(..., description="音频文件 (mp3/wav)"),
    category: str = Form(default="", description="分类名称"),
    tags: str = Form(default="", description="标签，逗号分隔"),
):
    """
    上传语音
    - 上传音频文件
    - 输入 category
    - 输入 tags（逗号分隔）
    - 自动生成 voice_id
    - 保存到 storage/voices/
    """
    if not file or not file.filename:
        return bad_request(msg="请选择音频文件")

    # 保存文件
    file_path = await save_upload_file(file)
    if not file_path:
        return bad_request(msg="文件上传失败，请检查文件格式和大小")

    # 创建数据库记录
    voice_id = voice_service.create_voice_entry(
        category=category,
        file_path=file_path,
        tags_str=tags,
    )

    # 返回创建的语音详情
    voice = voice_service.get_voice_detail(voice_id)
    return success(data=voice, msg="上传成功")


@router.post("/edit/{voice_id}")
async def edit_voice(
    voice_id: int,
    category: Optional[str] = Form(default=None, description="分类名称"),
    tags: Optional[str] = Form(default=None, description="标签，逗号分隔"),
    file: Optional[UploadFile] = File(default=None, description="替换音频文件"),
):
    """
    编辑语音
    - 可修改 category
    - 可修改 tags
    - 可替换音频文件
    """
    # 检查语音是否存在
    existing = voice_service.get_voice_detail(voice_id)
    if not existing:
        return not_found(msg=f"语音 ID={voice_id} 不存在")

    file_path = None

    # 如果上传了新文件
    if file and file.filename:
        new_path = await save_upload_file(file)
        if not new_path:
            return bad_request(msg="文件上传失败")
        # 删除旧文件
        delete_voice_file(existing["file_path"])
        file_path = new_path

    # 更新数据库
    success_flag = voice_service.update_voice_entry(
        voice_id=voice_id,
        category=category,
        file_path=file_path,
        tags_str=tags,
    )

    if not success_flag:
        return error(msg="更新失败", code=500)

    # 返回更新后的语音详情
    updated = voice_service.get_voice_detail(voice_id)
    return success(data=updated, msg="更新成功")


@router.delete("/delete/{voice_id}")
async def delete_voice(voice_id: int):
    """
    删除语音
    - 删除数据库记录
    - 删除本地文件
    - 删除 tags 关联
    """
    # 先获取语音信息（获取文件路径）
    existing = voice_service.get_voice_detail(voice_id)
    if not existing:
        return not_found(msg=f"语音 ID={voice_id} 不存在")

    # 删除数据库记录
    file_path = voice_service.delete_voice_entry(voice_id)

    # 删除本地文件
    if file_path:
        delete_voice_file(file_path)

    return success(msg="删除成功")