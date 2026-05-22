from .base import BaseClient
from .deepseek import DeepSeekClient
from .minimax import MiniMaxClient
from .mimo import MiMoClient

CLIENT_MAP = {
    "deepseek": DeepSeekClient,
    "minimax": MiniMaxClient,
    "mimo": MiMoClient,
}

def get_client(model_name: str, config: dict) -> BaseClient:
    client_cls = CLIENT_MAP.get(model_name)
    if client_cls is None:
        raise ValueError(f"不支持的模型: {model_name}，可选: {list(CLIENT_MAP.keys())}")
    return client_cls(config)
