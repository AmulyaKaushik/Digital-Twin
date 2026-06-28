from functools import lru_cache
from uuid import UUID

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Digital Twin API"
    app_env: str = "local"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    database_url: str = "postgresql+asyncpg://digital_twin:digital_twin@localhost:5432/digital_twin"

    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection_name: str = "digital_twin_memories"

    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"

    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = ""

    jwt_issuer: str = ""
    jwt_audience: str = ""

    upload_root: str = "/data/uploads"
    default_user_id: UUID = UUID("00000000-0000-0000-0000-000000000001")
    default_user_email: str = "local-user@digital-twin.dev"

    persona_max_memory_chunks: int = 100
    persona_max_context_chars: int = 20000


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
