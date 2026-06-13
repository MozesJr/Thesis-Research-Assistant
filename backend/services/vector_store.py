"""ChromaDB wrapper for storing and querying text chunk embeddings."""
from functools import lru_cache

import chromadb
from chromadb.config import Settings as ChromaSettings

from config import settings
from services.chunking import TextChunk
from services.embedding_service import get_embedding_service

COLLECTION_NAME = "paper_chunks"


class VectorStore:
    def __init__(self) -> None:
        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        self._embedder = get_embedding_service()

    def add_chunks(self, paper_id: str, chunks: list[TextChunk]) -> int:
        """Embed and upsert text chunks into the collection. Returns count added."""
        if not chunks:
            return 0

        texts = [c.text for c in chunks]
        embeddings = self._embedder.embed_texts(texts)

        ids = [c.chunk_id for c in chunks]
        metadatas = [
            {
                "paper_id": paper_id,
                "page": c.page,
                "section": c.section,
                "chunk_index": c.chunk_index,
            }
            for c in chunks
        ]

        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )
        return len(chunks)

    def query(
        self,
        query_text: str,
        n_results: int = 5,
        paper_id: str | None = None,
    ) -> dict:
        """Query top-k similar chunks, optionally filtered to a single paper."""
        query_embedding = self._embedder.embed_query(query_text)

        where = {"paper_id": paper_id} if paper_id else None

        return self._collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
        )

    def delete_paper(self, paper_id: str) -> None:
        """Remove all chunks belonging to a given paper (e.g. on re-upload/delete)."""
        self._collection.delete(where={"paper_id": paper_id})

    def count(self) -> int:
        return self._collection.count()


@lru_cache(maxsize=1)
def get_vector_store() -> VectorStore:
    """Singleton accessor so the ChromaDB client/collection is reused."""
    return VectorStore()