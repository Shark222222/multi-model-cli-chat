import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ChatResponse:
    content: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    elapsed_seconds: float = 0.0


class BaseClient(ABC):
    """多模型客户端的抽象基类，统一返回 ChatResponse。"""

    def __init__(self, config: dict):
        self.config = config
        self.model_name: str = ""
        self.api_key: str = ""
        self.endpoint: str = ""
        self._setup()

    @abstractmethod
    def _setup(self):
        """子类负责从 config 中读取模型名、API Key、endpoint。"""
        ...

    def chat(self, messages: list[dict], **kwargs) -> ChatResponse:
        """发送消息并返回统一的 ChatResponse。"""
        start = time.time()
        resp = self._send(messages, **kwargs)
        elapsed = time.time() - start
        return ChatResponse(
            content=resp["content"],
            model=resp.get("model", self.model_name),
            prompt_tokens=resp.get("prompt_tokens", 0),
            completion_tokens=resp.get("completion_tokens", 0),
            total_tokens=resp.get("total_tokens", 0),
            elapsed_seconds=round(elapsed, 2),
        )

    @abstractmethod
    def _send(self, messages: list[dict], **kwargs) -> dict:
        ...
