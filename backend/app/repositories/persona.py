from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.memory import Memory
from app.models.persona import PersonaProfile
from app.schemas.persona import PersonaProfileData


class PersonaRepository:
    async def get_by_user_id(
        self, db: AsyncSession, user_id: UUID
    ) -> PersonaProfile | None:
        """Retrieve an existing persona profile for a user."""
        result = await db.execute(
            select(PersonaProfile).where(PersonaProfile.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def upsert(
        self,
        db: AsyncSession,
        user_id: UUID,
        profile_data: PersonaProfileData,
        memory_count: int,
    ) -> PersonaProfile:
        """Insert a new profile or update the existing one for the user."""
        existing = await self.get_by_user_id(db, user_id)

        if existing is not None:
            existing.traits = profile_data.traits
            existing.values = profile_data.values
            existing.beliefs = profile_data.beliefs
            existing.communication_style = profile_data.communication_style
            existing.common_phrases = profile_data.common_phrases
            existing.humor_level = profile_data.humor_level
            existing.emotional_tone = profile_data.emotional_tone
            existing.decision_patterns = profile_data.decision_patterns
            existing.memory_count = memory_count
            existing.updated_at = datetime.now(timezone.utc)
            await db.flush()
            await db.refresh(existing)
            return existing

        profile = PersonaProfile(
            user_id=user_id,
            traits=profile_data.traits,
            values=profile_data.values,
            beliefs=profile_data.beliefs,
            communication_style=profile_data.communication_style,
            common_phrases=profile_data.common_phrases,
            humor_level=profile_data.humor_level,
            emotional_tone=profile_data.emotional_tone,
            decision_patterns=profile_data.decision_patterns,
            memory_count=memory_count,
        )
        db.add(profile)
        await db.flush()
        await db.refresh(profile)
        return profile

    async def get_memory_chunks(
        self,
        db: AsyncSession,
        user_id: UUID,
        limit: int = settings.persona_max_memory_chunks,
    ) -> list[Memory]:
        """Retrieve memory chunks for a user ordered by creation time."""
        result = await db.execute(
            select(Memory)
            .where(Memory.user_id == user_id)
            .order_by(Memory.created_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())
