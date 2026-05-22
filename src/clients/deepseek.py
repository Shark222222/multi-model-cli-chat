from openai import OpenAI

from .base import BaseClient


class DeepSeekClient(BaseClient):
    """DeepSeek API 客户端（兼容 OpenAI 接口）。"""

    def _setup(self):
        self.model_name = self.config["models"]["deepseek"]
        self.api_key = self.config["api_keys"]["deepseek"]
        self.endpoint = self.config["endpoints"]["deepseek"]
        self._client = OpenAI(api_key=self.api_key, base_url=self.endpoint)

    def _send(self, messages: list[dict], **kwargs) -> dict:
        max_tokens = kwargs.get("max_tokens", self.config.get("defaults", {}).get("max_tokens", 2048))
        temperature = kwargs.get("temperature", self.config.get("defaults", {}).get("temperature", 0.7))

        response = self._client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        usage = response.usage
        return {
            "content": response.choices[0].message.content or "",
            "model": response.model,
            "prompt_tokens": usage.prompt_tokens if usage else 0,
            "completion_tokens": usage.completion_tokens if usage else 0,
            "total_tokens": usage.total_tokens if usage else 0,
        }
