#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
负责加载和管理项目的各种配置
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    # 从项目根目录加载 .env
    project_root = Path(__file__).parent.parent
    load_dotenv(project_root / '.env')
except ImportError:
    pass  # python-dotenv 未安装时忽略


class Config:
    """配置管理类"""

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置管理器

        Args:
            config_path: 配置文件路径，默认为 config/api_config.yaml
        """
        if config_path is None:
            # 默认配置文件路径
            current_dir = Path(__file__).parent
            config_path = current_dir.parent / "config" / "api_config.yaml"

        self.config_path = Path(config_path)
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """
        加载配置文件

        Returns:
            配置字典
        """
        # 如果配置文件不存在，返回空配置（支持纯环境变量模式）
        if not self.config_path.exists():
            return {}

        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        return config if config else {}

    def get_model_config(self) -> Dict[str, Any]:
        """
        获取模型配置

        Returns:
            模型配置字典
        """
        return self.config.get('model_config', {})

    def get_agent_config(self) -> Dict[str, Any]:
        """
        获取 Agent 配置

        Returns:
            Agent 配置字典
        """
        return self.config.get('agent_config', {})

    def get_discussion_config(self) -> Dict[str, Any]:
        """
        获取讨论配置

        Returns:
            讨论配置字典
        """
        return self.config.get('discussion_config', {})

    def get_web_config(self) -> Dict[str, Any]:
        """
        获取 Web 服务配置

        Returns:
            Web 配置字典
        """
        return self.config.get('web_config', {})

    def get_base_url(self) -> str:
        """获取 API 基础 URL"""
        return os.getenv('API_BASE_URL', self.get_model_config().get('base_url', ''))

    def get_api_key(self) -> str:
        """获取 API 密钥"""
        return os.getenv('API_KEY', self.get_model_config().get('api_key', ''))

    def get_model_name(self) -> str:
        """获取模型名称"""
        return os.getenv('MODEL_NAME', self.get_model_config().get('model', ''))

    def get_temperature(self) -> float:
        """获取温度参数"""
        env_temp = os.getenv('TEMPERATURE')
        if env_temp:
            return float(env_temp)
        params = self.get_model_config().get('parameters', {})
        return params.get('temperature', 0.8)

    def get_max_tokens(self) -> int:
        """获取最大 token 数"""
        env_tokens = os.getenv('MAX_TOKENS')
        if env_tokens:
            return int(env_tokens)
        params = self.get_model_config().get('parameters', {})
        return params.get('max_tokens', 1000)

    def reload(self):
        """重新加载配置文件"""
        self.config = self._load_config()


# 全局配置实例
_global_config: Optional[Config] = None


def get_config(config_path: Optional[str] = None) -> Config:
    """
    获取全局配置实例

    Args:
        config_path: 配置文件路径

    Returns:
        配置实例
    """
    global _global_config

    if _global_config is None or config_path is not None:
        _global_config = Config(config_path)

    return _global_config


def set_config(config: Config):
    """
    设置全局配置实例

    Args:
        config: 配置实例
    """
    global _global_config
    _global_config = config
