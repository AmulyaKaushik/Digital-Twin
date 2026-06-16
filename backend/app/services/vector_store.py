from app.core.config import settings
from app.core.exceptions import ChromaDBFailureError
from app.schemas.chunks import TextChunk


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

    async def upsert_chunks(
        self,
        *,
        chunks: list[TextChunk],
        embeddings: list[list[float]],
        document_id: str,
        user_id: str,
        source_filename: str,
    ) -> None:
        try:
            collection = self._get_collection()
            collection.add(
                ids=[chunk.chunk_id for chunk in chunks],
                documents=[chunk.text for chunk in chunks],
                embeddings=embeddings,
                metadatas=[
                    {
                        "chunk_id": chunk.chunk_id,
                        "document_id": document_id,
                        "user_id": user_id,
                        "source_filename": source_filename,
                        "chunk_index": chunk.chunk_index,
                    }
                    for chunk in chunks
                ],
            )
        except Exception as exc:
            raise ChromaDBFailureError("Unable to store document chunks in ChromaDB.") from exc

    def _get_collection(self):
        import chromadb

        client = chromadb.HttpClient(host=self.host, port=self.port)
        return client.get_or_create_collection(name=self.collection_name)
