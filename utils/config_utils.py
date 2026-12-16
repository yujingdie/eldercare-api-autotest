# ./utils/config_utils.py
"""配置加载：config/config.yaml 是唯一配置源（base_url、账号、数据库、重置脚本路径）。"""
import os

import yaml

# 项目根目录：相对本文件自动定位（utils 的上一级），不依赖运行目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CONFIG = os.path.join(PROJECT_ROOT, "config", "config.yaml")


def load_config(path=DEFAULT_CONFIG):
    """读取 yaml 配置，返回 dict。"""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)
