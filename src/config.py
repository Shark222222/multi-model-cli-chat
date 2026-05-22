import os
from pathlib import Path

import yaml


def load_config(config_path: str = "config.yaml") -> dict:
    """加载 YAML 配置文件，支持环境变量覆盖 API Key。"""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(
            f"配置文件 {config_path} 不存在，请复制 config.yaml.template 为 config.yaml 并填入 API Key"
        )

    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # 环境变量覆盖（优先级更高）
    env_keys = {
        "deepseek": "DEEPSEEK_API_KEY",
        "minimax": "MINIMAX_API_KEY",
        "mimo": "MIMO_API_KEY",
    }
    for model, env_var in env_keys.items():
        env_val = os.environ.get(env_var)
        if env_val:
            config.setdefault("api_keys", {})[model] = env_val

    return config
