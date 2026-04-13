"""Load raw markdown documents from the data directory."""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

from app.config import DATA_RAW_DIR


class RawDocument(TypedDict):
    doc_id: str
    title: str
    source_type: str
    content: str
    tags: list[str]


_TAG_MAP: dict[str, list[str]] = {
    "ai_act_overview": ["eu_ai_act", "regulation", "risk_classification"],
    "nist_ai_rmf_summary": ["nist", "risk_management", "framework"],
    "internal_ai_policy_sample": ["internal_policy", "governance", "risk_tiers"],
    "vendor_risk_guideline": ["vendor", "procurement", "risk_assessment"],
    "model_governance_checklist": ["checklist", "governance", "lifecycle"],
    "incident_response_for_ai_systems": ["incident_response", "operations", "compliance"],
}


def load_raw_documents(data_dir: Path = DATA_RAW_DIR) -> list[RawDocument]:
    docs: list[RawDocument] = []
    for fp in sorted(data_dir.glob("*.md")):
        stem = fp.stem
        content = fp.read_text(encoding="utf-8")
        title = content.split("\n", 1)[0].lstrip("# ").strip() if content else stem
        docs.append(
            RawDocument(
                doc_id=stem,
                title=title,
                source_type="markdown",
                content=content,
                tags=_TAG_MAP.get(stem, []),
            )
        )
    return docs
