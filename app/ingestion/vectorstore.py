"""ChromaDB vector store management — build, persist, query."""

from __future__ import annotations

import json
from pathlib import Path

import chromadb

from app.config import CHROMA_PERSIST_DIR, TOP_K
from app.ingestion.chunking import Chunk, chunk_documents
from app.ingestion.embeddings import embed_texts
from app.ingestion.load_docs import load_raw_documents
from app.utils.logging import get_logger

log = get_logger(__name__)

COLLECTION_NAME = "ai_governance"

_client: chromadb.ClientAPI | None = None


def _get_client() -> chromadb.ClientAPI:
    global _client
    if _client is None:
        Path(CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    return _client


def build_vectorstore(force: bool = False) -> None:
    """Ingest raw docs, chunk, embed, and persist into ChromaDB."""
    client = _get_client()
    existing = [c.name for c in client.list_collections()]
    if COLLECTION_NAME in existing and not force:
        log.info("Collection '%s' already exists — skipping build.", COLLECTION_NAME)
        return
    if COLLECTION_NAME in existing:
        client.delete_collection(COLLECTION_NAME)

    docs = load_raw_documents()
    chunks = chunk_documents(docs)
    log.info("Embedding %d chunks...", len(chunks))
    texts = [c["content"] for c in chunks]
    embeddings = embed_texts(texts)

    collection = client.get_or_create_collection(COLLECTION_NAME)
    collection.add(
        ids=[c["chunk_id"] for c in chunks],
        embeddings=embeddings,
        documents=texts,
        metadatas=[
            {
                "doc_id": c["doc_id"],
                "title": c["title"],
                "source_type": c["source_type"],
                "section": c["section"],
                "tags": json.dumps(c["tags"]),
            }
            for c in chunks
        ],
    )
    log.info("Vector store built with %d chunks.", len(chunks))


def query_vectorstore(query: str, top_k: int = TOP_K) -> list[Chunk]:
    """Return the top-k most relevant chunks for a query."""
    client = _get_client()
    collection = client.get_collection(COLLECTION_NAME)
    query_embedding = embed_texts([query])[0]
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)

    chunks: list[Chunk] = []
    for i in range(len(results["ids"][0])):
        meta = results["metadatas"][0][i]
        chunks.append(
            Chunk(
                chunk_id=results["ids"][0][i],
                doc_id=meta["doc_id"],
                title=meta["title"],
                source_type=meta["source_type"],
                section=meta["section"],
                tags=json.loads(meta.get("tags", "[]")),
                content=results["documents"][0][i],
            )
        )
    return chunks
