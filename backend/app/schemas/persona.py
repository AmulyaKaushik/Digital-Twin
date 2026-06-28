from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PersonaProfileData(BaseModel):
    """The personality profile shape returned by the LLM and validated by Pydantic."""

    traits: list[str] = Field(default_factory=list)
    values: list[str] = Field(default_factory=list)
    beliefs: list[str] = Field(default_factory=list)
    communication_style: str = ""
    common_phrases: list[str] = Field(default_factory=list)
    humor_level: str = ""
    emotional_tone: str = ""
    decision_patterns: list[str] = Field(default_factory=list)


class PersonaProfileRead(BaseModel):
    """Full persona profile returned by API endpoints."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    traits: list[str]
    values: list[str]
    beliefs: list[str]
    communication_style: str
    common_phrases: list[str]
    humor_level: str
    emotional_tone: str
    decision_patterns: list[str]
    memory_count: int
    created_at: datetime
    updated_at: datetime


class PersonaGenerateRequest(BaseModel):
    """Optional request body for persona generation."""

    user_id: UUID | None = None


class PersonaErrorResponse(BaseModel):
    """Error response for persona endpoints."""

    detail: str
    error_code: str
