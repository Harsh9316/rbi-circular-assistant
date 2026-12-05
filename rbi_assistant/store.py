from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Hit:
    doc_id: str
    section: str
    text: str
    score: float


def _cos(a, b):
    return sum(x * y for x, y in zip(a, b))


class MemoryStore:
    """Simple in-memory vector store (cosine). Used for tests and small corpora."""

    def __init__(self, embedder):
        self.embedder = embedder
        self.items = []  # (chunk, vector)

    def add(self, chunks: list) -> None:
        vecs = self.embedder.embed([c.text for c in chunks])
        self.items.extend(zip(chunks, vecs))

    def search(self, query: str, k: int = 4) -> list:
        q = self.embedder.embed([query])[0]
        scored = sorted(((_cos(q, v), c) for c, v in self.items), key=lambda x: -x[0])
        return [Hit(c.doc_id, c.section, c.text, round(s, 4)) for s, c in scored[:k]]

    def get_section(self, doc_id: str, section: str):
        for c, _ in self.items:
            if c.doc_id == doc_id and c.section == section:
                return c.text
        return None


class ChromaStore:
    """Persistent vector store on ChromaDB with its default local embedding model."""

    def __init__(self, path: str = ".chroma", name: str = "circulars"):
        import chromadb
        self.col = chromadb.PersistentClient(path=path).get_or_create_collection(
            name, metadata={"hnsw:space": "cosine"})

    def add(self, chunks: list) -> None:
        self.col.upsert(
            ids=[c.chunk_id for c in chunks],
            documents=[c.text for c in chunks],
            metadatas=[{"doc_id": c.doc_id, "section": c.section} for c in chunks],
        )

    def search(self, query: str, k: int = 4) -> list:
        r = self.col.query(query_texts=[query], n_results=k)
        hits = []
        for doc, meta, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0]):
            hits.append(Hit(meta["doc_id"], meta["section"], doc, round(1 - dist, 4)))
        return hits

    def get_section(self, doc_id: str, section: str):
        r = self.col.get(ids=[f"{doc_id}::{section}"])
        return r["documents"][0] if r["documents"] else None
