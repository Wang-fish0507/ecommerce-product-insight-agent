import json
from urllib import request
from urllib.error import HTTPError, URLError
from collections.abc import Sequence

from app.core.config import Settings


class BaseLLMProvider:
    def summarize_topic(self, keywords: Sequence[str], examples: Sequence[str]) -> str:
        raise NotImplementedError

    def summarize_product(self, payload: dict) -> str:
        raise NotImplementedError


class MockLLMProvider(BaseLLMProvider):
    def summarize_topic(self, keywords: Sequence[str], examples: Sequence[str]) -> str:
        top_keywords = ", ".join(list(keywords)[:3])
        if top_keywords:
            return f"{top_keywords} feedback"
        if examples:
            return examples[0][:30]
        return "General feedback"

    def summarize_product(self, payload: dict) -> str:
        strengths = ", ".join(payload.get("top_strengths", [])[:2]) or "balanced strengths"
        weaknesses = ", ".join(payload.get("top_weaknesses", [])[:2]) or "limited downside"
        return f"Users praise {strengths}, while concerns center on {weaknesses}."


class DeepSeekProvider(BaseLLMProvider):
    def __init__(self, settings: Settings):
        self.api_key = settings.deepseek_api_key
        self.base_url = settings.deepseek_base_url.rstrip("/")
        self.model = settings.deepseek_model

    def _chat(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a concise e-commerce product-insight analyst."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "stream": False,
        }
        http_request = request.Request(
            url=f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        opener = request.build_opener(request.ProxyHandler({}))
        try:
            with opener.open(http_request, timeout=60) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"DeepSeek request failed with status {exc.code}: {error_body[:200]}") from exc
        except URLError as exc:
            raise RuntimeError(f"DeepSeek request failed: {exc.reason}") from exc
        return (body["choices"][0]["message"]["content"] or "").strip()

    def summarize_topic(self, keywords: Sequence[str], examples: Sequence[str]) -> str:
        prompt = (
            "Name this e-commerce review topic in 3 to 6 words.\n"
            f"Keywords: {', '.join(keywords[:8])}\n"
            f"Examples: {' | '.join(examples[:3])}"
        )
        return self._chat(prompt)

    def summarize_product(self, payload: dict) -> str:
        prompt = (
            "Generate a concise product-insight summary for a merchandising analyst.\n"
            f"Payload: {payload}\n"
            "Return exactly 2 sentences."
        )
        return self._chat(prompt)


class OpenAIProvider(BaseLLMProvider):
    def __init__(self, settings: Settings):
        self.api_key = settings.openai_api_key
        self.base_url = "https://api.openai.com/v1"
        self.model = settings.openai_model

    def _chat(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        }
        http_request = request.Request(
            url=f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        opener = request.build_opener(request.ProxyHandler({}))
        try:
            with opener.open(http_request, timeout=60) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"OpenAI request failed with status {exc.code}: {error_body[:200]}") from exc
        except URLError as exc:
            raise RuntimeError(f"OpenAI request failed: {exc.reason}") from exc
        return (body["choices"][0]["message"]["content"] or "").strip()

    def summarize_topic(self, keywords: Sequence[str], examples: Sequence[str]) -> str:
        prompt = (
            "Name this e-commerce review topic in 3 to 6 words.\n"
            f"Keywords: {', '.join(keywords[:8])}\n"
            f"Examples: {' | '.join(examples[:3])}"
        )
        return self._chat(prompt)

    def summarize_product(self, payload: dict) -> str:
        prompt = (
            "You are generating a concise product-insight summary for a merchandising analyst.\n"
            f"Payload: {payload}\n"
            "Return 2 sentences."
        )
        return self._chat(prompt)


def build_llm_provider(settings: Settings) -> BaseLLMProvider:
    if settings.llm_provider == "deepseek" and settings.deepseek_api_key:
        return DeepSeekProvider(settings)
    if settings.llm_provider == "openai" and settings.openai_api_key:
        return OpenAIProvider(settings)
    return MockLLMProvider()
