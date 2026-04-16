#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块
提供各种辅助功能
"""

import json
import yaml
from pathlib import Path
from typing import Any, Dict, List
from datetime import datetime


def ensure_directory(path: str) -> Path:
    """
    确保目录存在，不存在则创建

    Args:
        path: 目录路径

    Returns:
        Path 对象
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path


def save_json(data: Any, filepath: str) -> None:
    """
    保存数据到 JSON 文件

    Args:
        data: 要保存的数据
        filepath: 文件路径
    """
    filepath = Path(filepath)
    ensure_directory(filepath.parent)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(filepath: str) -> Any:
    """
    从 JSON 文件加载数据

    Args:
        filepath: 文件路径

    Returns:
        加载的数据
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_yaml(data: Any, filepath: str) -> None:
    """
    保存数据到 YAML 文件

    Args:
        data: 要保存的数据
        filepath: 文件路径
    """
    filepath = Path(filepath)
    ensure_directory(filepath.parent)

    with open(filepath, 'w', encoding='utf-8') as f:
        yaml.dump(data, f, allow_unicode=True, default_flow_style=False)


def load_yaml(filepath: str) -> Any:
    """
    从 YAML 文件加载数据

    Args:
        filepath: 文件路径

    Returns:
        加载的数据
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def get_timestamp() -> str:
    """
    获取当前时间戳字符串

    Returns:
        格式化的时间戳字符串
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def format_duration(seconds: float) -> str:
    """
    格式化时长

    Args:
        seconds: 秒数

    Returns:
        格式化的时长字符串
    """
    if seconds < 60:
        return f"{seconds:.1f}秒"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}分钟"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}小时"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    截断文本

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 后缀

    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """
    合并多个字典

    Args:
        *dicts: 要合并的字典

    Returns:
        合并后的字典
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def chunk_list(items: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    将列表分块

    Args:
        items: 原始列表
        chunk_size: 每块大小

    Returns:
        分块后的列表
    """
    return [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]


def generate_color_palette(n: int) -> List[str]:
    """
    生成颜色调色板

    Args:
        n: 颜色数量

    Returns:
        颜色代码列表
    """
    import colorsys

    colors = []
    for i in range(n):
        hue = i / n
        saturation = 0.7
        value = 0.8

        rgb = colorsys.hsv_to_rgb(hue, saturation, value)
        color_code = "#{:02x}{:02x}{:02x}".format(
            int(rgb[0] * 255),
            int(rgb[1] * 255),
            int(rgb[2] * 255)
        )
        colors.append(color_code)

    return colors


def safe_filename(filename: str) -> str:
    """
    将文件名转换为安全的文件名

    Args:
        filename: 原始文件名

    Returns:
        安全的文件名
    """
    import re

    # 移除或替换不安全的字符
    safe_name = re.sub(r'[\\/*?:"<>|]', '_', filename)
    safe_name = safe_name.replace(' ', '_')

    # 限制长度
    if len(safe_name) > 255:
        safe_name = safe_name[:255]

    return safe_name


def get_file_extension(filepath: str) -> str:
    """
    获取文件扩展名

    Args:
        filepath: 文件路径

    Returns:
        文件扩展名（包括点号）
    """
    return Path(filepath).suffix.lower()


def file_size_format(size_bytes: int) -> str:
    """
    格式化文件大小

    Args:
        size_bytes: 文件大小（字节）

    Returns:
        格式化的大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f}{unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f}PB"


def validate_mbti_types(mbti_types: List[str]) -> List[str]:
    """
    验证 MBTI 类型列表

    Args:
        mbti_types: MBTI 类型列表

    Returns:
        有效的 MBTI 类型列表
    """
    from ..mbti.personalities import get_all_mbti_types

    valid_types = get_all_mbti_types()
    valid_mbti_types = []

    for mbti_type in mbti_types:
        mbti_type_upper = mbti_type.upper()
        if mbti_type_upper in valid_types:
            valid_mbti_types.append(mbti_type_upper)
        else:
            print(f"警告: 未知的 MBTI类型 '{mbti_type}'，已跳过")

    return valid_mbti_types


def extract_topic_from_input(user_input: str) -> str:
    """
    从用户输入中提取讨论主题

    Args:
        user_input: 用户输入

    Returns:
        提取的主题
    """
    # 移除常见的前缀
    prefixes = ["讨论主题：", "topic:", "主题:", "discuss:", "让我们讨论"]
    for prefix in prefixes:
        if user_input.lower().startswith(prefix.lower()):
            return user_input[len(prefix):].strip()

    return user_input.strip()


def create_prompt_template(template: str, **kwargs) -> str:
    """
    创建提示模板

    Args:
        template: 模板字符串
        **kwargs: 模板变量

    Returns:
        填充后的模板字符串
    """
    return template.format(**kwargs)


def rate_limit_delay(delay: float, max_delay: float = 5.0) -> float:
    """
    计算速率限制延迟

    Args:
        delay: 基础延迟
        max_delay: 最大延迟

    Returns:
        实际延迟时间
    """
    import random
    import time

    # 添加随机抖动
    jitter = random.uniform(0, delay * 0.1)
    actual_delay = min(delay + jitter, max_delay)

    time.sleep(actual_delay)

    return actual_delay
