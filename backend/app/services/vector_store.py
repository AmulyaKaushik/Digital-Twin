from app.core.config import settings


class VectorStoreService:
    def __init__(
        self,
        host: str = settings.chroma_host,
        port: int = settings.chroma_port,
        collection_name: str = settings.chroma_collection_name,
    ) -> None:
        self.host = host
        self.port = port
        self.collection_name = collection_name

    async def upsert_memories(self) -> None:
        raise NotImplementedError("Vector store business logic is not implemented yet.")
