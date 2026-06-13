"""Pluggable embedding provider: local sentence-transformers or OpenAI."""
from functools import lru_cache

from config import settings


class EmbeddingService:
    """Wraps an embedding backend and exposes a uniform `embed_texts` method."""

    def __init__(self) -> None:
        self.provider = settings.embedding_provider
        self._model = None
        self._openai_client = None

        if self.provider == "local":
            self._load_local_model()
        elif self.provider == "openai":
            self._load_openai_client()
        else:
            raise ValueError(f"Unknown embedding provider: {self.provider}")

    def _load_local_model(self) -> None:
        from sentence_transformers import SentenceTransformer

        self._model = SentenceTransformer(settings.embedding_model_local)

    def _load_openai_client(self) -> None:
        from openai import OpenAI

        self._openai_client = OpenAI(api_key=settings.openai_api_key)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding vector per input text."""
        if not texts:
            return []

        if self.provider == "local":
            embeddings = self._model.encode(texts, convert_to_numpy=False)
            return [list(map(float, e)) for e in embeddings]

        if self.provider == "openai":
            response = self._openai_client.embeddings.create(
                model=settings.embedding_model_openai,
                input=texts,
            )
            return [item.embedding for item in response.data]

        raise ValueError(f"Unknown embedding provider: {self.provider}")

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    """Singleton accessor so the (potentially heavy) model loads only once."""
    return EmbeddingService()