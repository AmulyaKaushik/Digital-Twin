"""Unit tests for persona generation and retrieval endpoints."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.database import get_db_session
from app.main import app


def _mock_db_session():
    """Create a mock AsyncSession with async commit/refresh/rollback."""
    session = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.rollback = AsyncMock()
    return session

TEST_USER_ID = UUID("00000000-0000-0000-0000-000000000001")

VALID_LLM_RESPONSE = """{
  "traits": ["analytical", "empathetic", "curious"],
  "values": ["honesty", "growth", "family"],
  "beliefs": ["continuous learning is essential"],
  "communication_style": "Direct but warm, uses questions to engage",
  "common_phrases": ["let me think about that", "interesting point"],
  "humor_level": "Moderate, enjoys wordplay",
  "emotional_tone": "Generally optimistic with thoughtful undertones",
  "decision_patterns": ["weighs pros and cons", "seeks input from others"]
}"""


def _make_memory(content: str, index: int = 0) -> MagicMock:
    """Create a mock Memory object."""
    m = MagicMock()
    m.id = uuid4()
    m.user_id = TEST_USER_ID
    m.content = content
    m.chunk_index = index
    m.created_at = datetime.now(timezone.utc)
    return m


def _make_persona_profile() -> MagicMock:
    """Create a mock PersonaProfile ORM object."""
    now = datetime.now(timezone.utc)
    p = MagicMock()
    p.id = uuid4()
    p.user_id = TEST_USER_ID
    p.traits = ["analytical", "empathetic", "curious"]
    p.values = ["honesty", "growth", "family"]
    p.beliefs = ["continuous learning is essential"]
    p.communication_style = "Direct but warm, uses questions to engage"
    p.common_phrases = ["let me think about that", "interesting point"]
    p.humor_level = "Moderate, enjoys wordplay"
    p.emotional_tone = "Generally optimistic with thoughtful undertones"
    p.decision_patterns = ["weighs pros and cons", "seeks input from others"]
    p.memory_count = 3
    p.created_at = now
    p.updated_at = now
    return p


client = TestClient(app)


# ---------------------------------------------------------------------------
# POST /api/v1/persona/generate
# ---------------------------------------------------------------------------


@patch("app.services.persona.OpenRouterClient")
@patch("app.services.persona.PersonaRepository")
def test_generate_persona_success(mock_repo_cls, mock_llm_cls):
    """Successful generation returns 201 with a valid persona profile."""
    memories = [
        _make_memory("I love solving complex puzzles."),
        _make_memory("Family dinners are my favorite part of the week."),
        _make_memory("Honesty is the most important value to me."),
    ]

    mock_repo = MagicMock()
    mock_repo.get_memory_chunks = AsyncMock(return_value=memories)
    profile = _make_persona_profile()
    mock_repo.upsert = AsyncMock(return_value=profile)
    mock_repo_cls.return_value = mock_repo

    mock_llm = MagicMock()
    mock_llm.complete = AsyncMock(return_value=VALID_LLM_RESPONSE)
    mock_llm_cls.return_value = mock_llm

    mock_db = _mock_db_session()

    async def _fake_db():
        yield mock_db

    app.dependency_overrides[get_db_session] = _fake_db
    try:
        with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
            from app.services.persona import PersonaService

            mock_factory.return_value = PersonaService(
                repository=mock_repo, llm_client=mock_llm
            )

            response = client.post(
                "/api/v1/persona/generate",
                json={"user_id": str(TEST_USER_ID)},
            )
    finally:
        app.dependency_overrides.pop(get_db_session, None)

    assert response.status_code == 201
    data = response.json()
    assert data["user_id"] == str(TEST_USER_ID)
    assert "analytical" in data["traits"]
    assert data["communication_style"] == "Direct but warm, uses questions to engage"
    assert data["memory_count"] == 3


@patch("app.services.persona.OpenRouterClient")
@patch("app.services.persona.PersonaRepository")
def test_generate_persona_no_memories(mock_repo_cls, mock_llm_cls):
    """When no memories exist, returns 404."""
    mock_repo = MagicMock()
    mock_repo.get_memory_chunks = AsyncMock(return_value=[])
    mock_repo_cls.return_value = mock_repo

    mock_llm = MagicMock()
    mock_llm_cls.return_value = mock_llm

    with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
        from app.services.persona import PersonaService

        mock_factory.return_value = PersonaService(
            repository=mock_repo, llm_client=mock_llm
        )

        response = client.post(
            "/api/v1/persona/generate",
            json={"user_id": str(TEST_USER_ID)},
        )

    assert response.status_code == 404
    data = response.json()
    assert data["error_code"] == "memories_not_found"


@patch("app.services.persona.OpenRouterClient")
@patch("app.services.persona.PersonaRepository")
def test_generate_persona_openrouter_failure(mock_repo_cls, mock_llm_cls):
    """When OpenRouter fails, returns 502."""
    from app.core.exceptions import OpenRouterError

    memories = [_make_memory("Some memory content.")]

    mock_repo = MagicMock()
    mock_repo.get_memory_chunks = AsyncMock(return_value=memories)
    mock_repo_cls.return_value = mock_repo

    mock_llm = MagicMock()
    mock_llm.complete = AsyncMock(side_effect=OpenRouterError("API is down"))
    mock_llm_cls.return_value = mock_llm

    with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
        from app.services.persona import PersonaService

        mock_factory.return_value = PersonaService(
            repository=mock_repo, llm_client=mock_llm
        )

        response = client.post(
            "/api/v1/persona/generate",
            json={"user_id": str(TEST_USER_ID)},
        )

    assert response.status_code == 502
    data = response.json()
    assert data["error_code"] == "openrouter_error"


@patch("app.services.persona.OpenRouterClient")
@patch("app.services.persona.PersonaRepository")
def test_generate_persona_invalid_llm_json(mock_repo_cls, mock_llm_cls):
    """When LLM returns non-JSON, returns 422."""
    memories = [_make_memory("Some memory content.")]

    mock_repo = MagicMock()
    mock_repo.get_memory_chunks = AsyncMock(return_value=memories)
    mock_repo_cls.return_value = mock_repo

    mock_llm = MagicMock()
    mock_llm.complete = AsyncMock(
        return_value="Here is your profile: it's great!"
    )
    mock_llm_cls.return_value = mock_llm

    with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
        from app.services.persona import PersonaService

        mock_factory.return_value = PersonaService(
            repository=mock_repo, llm_client=mock_llm
        )

        response = client.post(
            "/api/v1/persona/generate",
            json={"user_id": str(TEST_USER_ID)},
        )

    assert response.status_code == 422
    data = response.json()
    assert data["error_code"] == "invalid_llm_response"


@patch("app.services.persona.OpenRouterClient")
@patch("app.services.persona.PersonaRepository")
def test_generate_persona_markdown_fenced_json(mock_repo_cls, mock_llm_cls):
    """LLM response wrapped in markdown fences is still parsed successfully."""
    memories = [_make_memory("I value honesty above all.")]

    mock_repo = MagicMock()
    mock_repo.get_memory_chunks = AsyncMock(return_value=memories)
    profile = _make_persona_profile()
    mock_repo.upsert = AsyncMock(return_value=profile)
    mock_repo_cls.return_value = mock_repo

    fenced_response = f"```json\n{VALID_LLM_RESPONSE}\n```"
    mock_llm = MagicMock()
    mock_llm.complete = AsyncMock(return_value=fenced_response)
    mock_llm_cls.return_value = mock_llm

    mock_db = _mock_db_session()

    async def _fake_db():
        yield mock_db

    app.dependency_overrides[get_db_session] = _fake_db
    try:
        with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
            from app.services.persona import PersonaService

            mock_factory.return_value = PersonaService(
                repository=mock_repo, llm_client=mock_llm
            )

            response = client.post(
                "/api/v1/persona/generate",
                json={"user_id": str(TEST_USER_ID)},
            )
    finally:
        app.dependency_overrides.pop(get_db_session, None)

    assert response.status_code == 201


# ---------------------------------------------------------------------------
# GET /api/v1/persona/{user_id}
# ---------------------------------------------------------------------------


@patch("app.services.persona.PersonaRepository")
def test_get_persona_success(mock_repo_cls):
    """Retrieving an existing profile returns 200."""
    profile = _make_persona_profile()

    mock_repo = MagicMock()
    mock_repo.get_by_user_id = AsyncMock(return_value=profile)
    mock_repo_cls.return_value = mock_repo

    with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
        from app.services.persona import PersonaService

        mock_factory.return_value = PersonaService(
            repository=mock_repo, llm_client=MagicMock()
        )

        response = client.get(f"/api/v1/persona/{TEST_USER_ID}")

    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == str(TEST_USER_ID)
    assert "analytical" in data["traits"]


@patch("app.services.persona.PersonaRepository")
def test_get_persona_not_found(mock_repo_cls):
    """When no profile exists, returns 404."""
    mock_repo = MagicMock()
    mock_repo.get_by_user_id = AsyncMock(return_value=None)
    mock_repo_cls.return_value = mock_repo

    with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
        from app.services.persona import PersonaService

        mock_factory.return_value = PersonaService(
            repository=mock_repo, llm_client=MagicMock()
        )

        response = client.get(f"/api/v1/persona/{TEST_USER_ID}")

    assert response.status_code == 404
    data = response.json()
    assert data["error_code"] == "profile_not_found"


@patch("app.services.persona.OpenRouterClient")
@patch("app.services.persona.PersonaRepository")
def test_generate_persona_regeneration(mock_repo_cls, mock_llm_cls):
    """Regeneration with existing profile updates it (upsert is called)."""
    memories = [
        _make_memory("I recently started meditating."),
        _make_memory("I've changed my mind about remote work."),
    ]

    mock_repo = MagicMock()
    mock_repo.get_memory_chunks = AsyncMock(return_value=memories)

    updated_profile = _make_persona_profile()
    updated_profile.memory_count = 2
    mock_repo.upsert = AsyncMock(return_value=updated_profile)
    mock_repo_cls.return_value = mock_repo

    mock_llm = MagicMock()
    mock_llm.complete = AsyncMock(return_value=VALID_LLM_RESPONSE)
    mock_llm_cls.return_value = mock_llm

    mock_db = _mock_db_session()

    async def _fake_db():
        yield mock_db

    app.dependency_overrides[get_db_session] = _fake_db
    try:
        with patch("app.api.v1.routers.persona.get_persona_service") as mock_factory:
            from app.services.persona import PersonaService

            mock_factory.return_value = PersonaService(
                repository=mock_repo, llm_client=mock_llm
            )

            response = client.post(
                "/api/v1/persona/generate",
                json={"user_id": str(TEST_USER_ID)},
            )
    finally:
        app.dependency_overrides.pop(get_db_session, None)

    assert response.status_code == 201
    # Verify upsert was called (supports both create and update)
    mock_repo.upsert.assert_called_once()


# ---------------------------------------------------------------------------
# PersonaService unit tests (no HTTP layer)
# ---------------------------------------------------------------------------


class TestPersonaServiceParsing:
    """Test the _parse_llm_response and _build_memory_context helpers."""

    def _get_service(self):
        from app.services.persona import PersonaService

        return PersonaService(
            repository=MagicMock(), llm_client=MagicMock()
        )

    def test_parse_valid_json(self):
        service = self._get_service()
        result = service._parse_llm_response(VALID_LLM_RESPONSE)
        assert result.traits == ["analytical", "empathetic", "curious"]
        assert result.humor_level == "Moderate, enjoys wordplay"

    def test_parse_fenced_json(self):
        service = self._get_service()
        fenced = f"```json\n{VALID_LLM_RESPONSE}\n```"
        result = service._parse_llm_response(fenced)
        assert result.traits == ["analytical", "empathetic", "curious"]

    def test_parse_invalid_json_raises(self):
        from app.core.exceptions import InvalidLLMResponseError

        service = self._get_service()
        with pytest.raises(InvalidLLMResponseError):
            service._parse_llm_response("not json at all")

    def test_build_memory_context(self):
        service = self._get_service()
        memories = [_make_memory(f"Memory {i}") for i in range(3)]
        context = service._build_memory_context(memories)
        assert "Memory 0" in context
        assert "Memory 2" in context
        assert "\n---\n" in context
