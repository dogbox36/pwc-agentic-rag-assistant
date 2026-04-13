"""Deterministic dummy LLM for offline/grading mode."""

from __future__ import annotations


class DummyLLM:
    """Returns deterministic responses so the full pipeline works without a real model."""

    def generate(self, prompt: str) -> str:
        prompt_lower = prompt.lower()

        if "rewrite" in prompt_lower or "rephrase" in prompt_lower:
            # query rewrite
            return prompt.split("\n")[-1].strip() if "\n" in prompt else prompt.strip()

        if "classify" in prompt_lower or "intent" in prompt_lower:
            return "factual_question"

        if "synthesize" in prompt_lower or "answer" in prompt_lower:
            return (
                "Based on the retrieved documents, the EU AI Act classifies AI systems "
                "into four risk tiers. High-risk AI systems must meet strict requirements "
                "including documentation, risk management, and post-market monitoring. "
                "Organizations should refer to Articles 6-49 for the full set of obligations."
            )

        if "check" in prompt_lower or "self-check" in prompt_lower:
            return "pass"

        if "compare" in prompt_lower:
            return (
                "The internal policy covers risk classification and incident response. "
                "However, it does not fully address conformity assessment procedures "
                "required by the EU AI Act for high-risk systems."
            )

        if "gap" in prompt_lower:
            return (
                "Gaps identified: conformity assessment process is not defined, "
                "post-market monitoring plan is missing, and CE marking procedure "
                "is not referenced."
            )

        return (
            "This is a dummy LLM response. The system is running in dummy mode "
            "because no local model is configured. Set LLM_MODE=ollama to use a real model."
        )
