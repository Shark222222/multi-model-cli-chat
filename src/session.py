import json
from datetime import datetime
from pathlib import Path
from typing import Optional


class Session:
    """管理对话上下文记忆和历史记录持久化。"""

    def __init__(self, save_dir: str = "./sessions"):
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)
        self.messages: list[dict] = []
        self.session_id: str = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.token_stats: list[dict] = []

    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})

    def record_usage(self, model: str, response):
        """记录一次对话的 Token 用量和耗时。"""
        self.token_stats.append({
            "model": model,
            "prompt_tokens": response.prompt_tokens,
            "completion_tokens": response.completion_tokens,
            "total_tokens": response.total_tokens,
            "elapsed_seconds": response.elapsed_seconds,
        })

    def get_statistics(self) -> dict:
        if not self.token_stats:
            return {"rounds": 0, "total_prompt_tokens": 0, "total_completion_tokens": 0, "total_tokens": 0, "total_elapsed": 0.0}

        return {
            "rounds": len(self.token_stats),
            "total_prompt_tokens": sum(s["prompt_tokens"] for s in self.token_stats),
            "total_completion_tokens": sum(s["completion_tokens"] for s in self.token_stats),
            "total_tokens": sum(s["total_tokens"] for s in self.token_stats),
            "total_elapsed": round(sum(s["elapsed_seconds"] for s in self.token_stats), 2),
        }

    def clear(self):
        self.messages.clear()

    def reset_stats(self):
        self.token_stats.clear()

    def save(self, filename: Optional[str] = None):
        """保存当前对话历史到 JSON 文件。"""
        if filename is None:
            filename = f"chat_{self.session_id}.json"
        filepath = self.save_dir / filename
        data = {
            "session_id": self.session_id,
            "saved_at": datetime.now().isoformat(),
            "messages": self.messages,
            "statistics": self.get_statistics(),
            "token_stats": self.token_stats,
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return filepath

    def load(self, filepath: str):
        """从 JSON 文件恢复对话历史。"""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.messages = data.get("messages", [])
        self.session_id = data.get("session_id", self.session_id)
        self.token_stats = data.get("token_stats", [])
