from __future__ import annotations

import json
import re
from typing import Any

import httpx

from fixzed.config import FixzedConfig


class OllamaError(Exception):
    pass


class OllamaClient:
    def __init__(self, config: FixzedConfig):
        self.config = config
        self.base = config.ollama_host.rstrip("/")
        self._models_cache: list[str] | None = None

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url=self.base,
            timeout=httpx.Timeout(self.config.timeout_seconds, connect=10.0),
        )

    def ping(self) -> bool:
        try:
            with self._client() as c:
                r = c.get("/api/tags")
                if r.status_code == 200:
                    data = r.json()
                    self._models_cache = [m["name"] for m in data.get("models", [])]
                    return True
                return False
        except httpx.HTTPError:
            return False

    def list_models(self) -> list[str]:
        if self._models_cache is not None:
            return self._models_cache
        with self._client() as c:
            r = c.get("/api/tags")
            r.raise_for_status()
            data = r.json()
            self._models_cache = [m["name"] for m in data.get("models", [])]
            return self._models_cache

    def resolve_model(self, preferred: str | None = None) -> str:
        available = set(self.list_models())
        if not available:
            raise OllamaError(
                "No models installed. Run: ollama pull qwen2.5-coder:7b"
            )
        want = preferred or self.config.model
        if want in available:
            return want
        for name in available:
            if want.split(":")[0] in name:
                return name
        for fb in self.config.fallback_models:
            if fb in available:
                return fb
        return next(iter(sorted(available)))

    def generate(
        self,
        prompt: str,
        *,
        system: str,
        model: str | None = None,
        json_mode: bool = True,
    ) -> str:
        model = model or self.resolve_model()
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "options": {
                "temperature": self.config.temperature,
                "num_predict": 4096,
            },
        }
        if json_mode:
            payload["format"] = "json"
        with self._client() as c:
            r = c.post("/api/generate", json=payload)
            if r.status_code != 200:
                raise OllamaError(f"Ollama error {r.status_code}: {r.text[:500]}")
            data = r.json()
            return data.get("response", "")

    @staticmethod
    def parse_json_response(text: str) -> dict[str, Any]:
        text = text.strip()
        if not text:
            raise OllamaError("Empty model response")
        fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if fence:
            text = fence.group(1).strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            end = text.rfind("}")
            if start >= 0 and end > start:
                return json.loads(text[start : end + 1])
            raise OllamaError(f"Invalid JSON from model: {text[:200]}...") from None
