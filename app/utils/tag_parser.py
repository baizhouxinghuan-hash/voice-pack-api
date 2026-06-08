"""
标签解析与清洗逻辑
"""

from typing import List


def parse_tags(tags_str: str) -> List[str]:
    """
    解析标签字符串
    输入: "搞笑, 哈哈, 离谱"
    处理:
      1. 按逗号分割
      2. 去除首尾空格
      3. 去除空字符串
      4. 去重
      5. 统一小写（仅对英文有效，中文不变）
    返回: ["搞笑", "哈哈", "离谱"]
    """
    if not tags_str or not tags_str.strip():
        return []

    parts = tags_str.split(",")
    result = []
    seen = set()

    for part in parts:
        tag = part.strip().lower()
        if tag and tag not in seen:
            seen.add(tag)
            result.append(tag)

    return result


def clean_category(category: str) -> str:
    """
    清洗分类名称
    - 去除首尾空格
    - 统一小写（仅对英文有效，中文不变）
    - 去除空字符串
    """
    if not category or not category.strip():
        return ""
    return category.strip().lower()
