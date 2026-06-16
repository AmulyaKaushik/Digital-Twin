from pydantic import BaseModel


class TextChunk(BaseModel):
    chunk_id: str
    text: str
    chunk_index: int
