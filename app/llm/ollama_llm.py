"""Ollama-backed LLM backend."""

from __future__ import annotations

import requests

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL
from app.utils.logging import get_logger

log = get_logger(__name__)


class OllamaLLM:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def generate(self, prompt: str) -> str:
        try:
            resp = requests.post(
                f"{self.base_url}/api/generate",
                json={"model": self.model, "prompt": prompt, "stream": False},
                timeout=120,
            )
            resp.raise_for_status()
            return resp.json().get("response", "").strip()
        except Exception as exc:
            log.warning("Ollama call failed (%s), falling back to dummy.", exc)
            from app.llm.dummy_llm import DummyLLM
            return DummyLLM().generate(prompt)
