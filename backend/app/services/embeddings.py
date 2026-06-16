from app.core.config import settings
from app.core.exceptions import EmbeddingFailureError


class EmbeddingService:
    def __init__(self, model_name: str = settings.embedding_model_name) -> None:
        self.model_name = model_name
        self._model = None

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        try:
            model = self._get_model()
            embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
            return embeddings.tolist()
        except Exception as exc:
            raise EmbeddingFailureError("Unable to generate embeddings for document chunks.") from exc

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model
