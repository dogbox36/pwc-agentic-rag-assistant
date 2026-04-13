"""Test retrieval output shape (requires vector store to be built)."""

import pytest

from app.ingestion.vectorstore import build_vectorstore, query_vectorstore


@pytest.fixture(scope="module", autouse=True)
def _build_store():
    build_vectorstore()


def test_query_returns_list():
    results = query_vectorstore("EU AI Act high-risk", top_k=3)
    assert isinstance(results, list)
    assert len(results) <= 3


def test_chunk_has_required_fields():
    results = query_vectorstore("risk management", top_k=1)
    assert len(results) >= 1
    chunk = results[0]
    assert "doc_id" in chunk
    assert "title" in chunk
    assert "section" in chunk
    assert "content" in chunk
    assert "tags" in chunk
