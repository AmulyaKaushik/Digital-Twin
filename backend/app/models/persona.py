from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PersonaProfile(Base):
    __tablename__ = "persona_profiles"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id"), unique=True, index=True
    )
    traits: Mapped[list] = mapped_column(JSON, default=list)
    values: Mapped[list] = mapped_column(JSON, default=list)
    beliefs: Mapped[list] = mapped_column(JSON, default=list)
    communication_style: Mapped[str] = mapped_column(String(255), default="")
    common_phrases: Mapped[list] = mapped_column(JSON, default=list)
    humor_level: Mapped[str] = mapped_column(String(64), default="")
    emotional_tone: Mapped[str] = mapped_column(String(64), default="")
    decision_patterns: Mapped[list] = mapped_column(JSON, default=list)
    memory_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )
