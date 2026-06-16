from app.core.config import settings


class EmbeddingService:
    def __init__(self, model_name: str = settings.embedding_model_name) -> None:
        self.model_name = model_name

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        _ = texts
        raise NotImplementedError("Embedding business logic is not implemented yet.")
