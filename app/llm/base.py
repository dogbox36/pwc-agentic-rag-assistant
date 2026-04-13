"""Factory for selecting the active LLM backend."""

from __future__ import annotations

from typing import Protocol

from app.config import LLM_MODE


class LLMBackend(Protocol):
    def generate(self, prompt: str) -> str: ...


def get_llm() -> LLMBackend:
    if LLM_MODE == "ollama":
        from app.llm.ollama_llm import OllamaLLM
        return OllamaLLM()
    from app.llm.dummy_llm import DummyLLM
    return DummyLLM()
