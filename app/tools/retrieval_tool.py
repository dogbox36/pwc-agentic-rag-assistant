"""RAG retrieval tool — vector search over ingested documents."""

from __future__ import annotations

from app.graph.state import RetrievedDocument
from app.ingestion.vectorstore import query_vectorstore


def retrieval_tool(query: str, top_k: int = 5) -> list[RetrievedDocument]:
    """Search the vector store and return typed document results."""
    chunks = query_vectorstore(query, top_k=top_k)
    return [
        RetrievedDocument(
            doc_id=c["doc_id"],
            title=c["title"],
            source_type=c["source_type"],
            section=c["section"],
            tags=c["tags"],
            content=c["content"],
            score=0.0,  # ChromaDB distance not exposed here as score; placeholder
        )
        for c in chunks
    ]
