import json
import logging
import re
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import (
    InvalidLLMResponseError,
    MemoriesNotFoundError,
    OpenRouterError,
    PersonaDatabaseError,
)
from app.repositories.persona import PersonaRepository
from app.schemas.persona import PersonaProfileData, PersonaProfileRead
from app.services.llm import OpenRouterClient

logger = logging.getLogger(__name__)

PERSONA_SYSTEM_PROMPT = """You are a personality analyst. You will receive a collection of text memories belonging to a single person. Analyze them and produce a structured personality profile.

You MUST respond with valid JSON only. Do NOT include markdown formatting, code fences, or any explanatory text.

The JSON must match this exact schema:
{
  "traits": ["list of personality traits"],
  "values": ["list of core values"],
  "beliefs": ["list of beliefs"],
  "communication_style": "description of how they communicate",
  "common_phrases": ["list of phrases they commonly use"],
  "humor_level": "description of their humor style and frequency",
  "emotional_tone": "description of their overall emotional tone",
  "decision_patterns": ["list of patterns in how they make decisions"]
}

Rules:
- Each list should contain 3-8 items based on evidence in the memories.
- String fields should be concise descriptions (1-2 sentences max).
- If there is insufficient evidence for a field, use an empty list [] or an empty string "".
- Base your analysis strictly on the provided memories. Do not invent details."""


class PersonaService:
    def __init__(
        self,
        repository: PersonaRepository,
        llm_client: OpenRouterClient,
    ) -> None:
        self.repository = repository
        self.llm_client = llm_client

    async def generate_profile(
        self, db: AsyncSession, user_id: UUID
    ) -> PersonaProfileRead:
        """Generate (or regenerate) a personality profile from stored memory chunks."""

        # 1. Fetch memory chunks
        memories = await self.repository.get_memory_chunks(db, user_id)
        if not memories:
            raise MemoriesNotFoundError(
                f"No memory chunks found for user {user_id}. "
                "Upload documents first to generate a personality profile."
            )

        # 2. Build compact context
        context = self._build_memory_context(memories)
        memory_count = len(memories)
        logger.info(
            "Building persona for user %s from %d memory chunks (%d chars)",
            user_id,
            memory_count,
            len(context),
        )

        # 3. Call LLM
        messages = [
            {"role": "system", "content": PERSONA_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Here are {memory_count} memories from this person. "
                    f"Analyze them and produce the personality profile JSON.\n\n"
                    f"--- MEMORIES ---\n{context}\n--- END MEMORIES ---"
                ),
            },
        ]

        try:
            raw_response = await self.llm_client.complete(messages)
        except OpenRouterError:
            raise
        except Exception as exc:
            raise OpenRouterError(
                f"Unexpected error calling OpenRouter: {exc}"
            ) from exc

        # 4. Parse and validate LLM output
        profile_data = self._parse_llm_response(raw_response)

        # 5. Persist to database
        try:
            profile = await self.repository.upsert(
                db, user_id, profile_data, memory_count
            )
            await db.commit()
            await db.refresh(profile)
        except Exception as exc:
            await db.rollback()
            raise PersonaDatabaseError(
                f"Failed to store persona profile: {exc}"
            ) from exc

        return PersonaProfileRead.model_validate(profile)

    async def get_profile(
        self, db: AsyncSession, user_id: UUID
    ) -> PersonaProfileRead | None:
        """Retrieve an existing persona profile."""
        profile = await self.repository.get_by_user_id(db, user_id)
        if profile is None:
            return None
        return PersonaProfileRead.model_validate(profile)

    def _build_memory_context(self, memories) -> str:
        """Concatenate memory chunks into a compact context string."""
        parts: list[str] = []
        total_chars = 0
        max_chars = settings.persona_max_context_chars

        for memory in memories:
            text = memory.content.strip()
            if not text:
                continue
            if total_chars + len(text) + 5 > max_chars:
                remaining = max_chars - total_chars - 5
                if remaining > 50:
                    parts.append(text[:remaining] + "...")
                break
            parts.append(text)
            total_chars += len(text) + 5  # account for separator

        return "\n---\n".join(parts)

    def _parse_llm_response(self, raw: str) -> PersonaProfileData:
        """Parse LLM response text into a validated PersonaProfileData."""
        # Strip markdown code fences if present
        cleaned = raw.strip()
        cleaned = re.sub(r"^```(?:json)?\s*\n?", "", cleaned)
        cleaned = re.sub(r"\n?```\s*$", "", cleaned)
        cleaned = cleaned.strip()

        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            logger.error("LLM returned invalid JSON: %s", raw[:500])
            raise InvalidLLMResponseError(
                f"LLM response is not valid JSON: {exc}"
            ) from exc

        try:
            return PersonaProfileData.model_validate(parsed)
        except Exception as exc:
            logger.error("LLM JSON failed schema validation: %s", raw[:500])
            raise InvalidLLMResponseError(
                f"LLM response does not match expected schema: {exc}"
            ) from exc


def get_persona_service() -> PersonaService:
    return PersonaService(
        repository=PersonaRepository(),
        llm_client=OpenRouterClient(),
    )
