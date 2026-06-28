from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.dependencies import CurrentUser, DbSession
from app.core.config import settings
from app.core.exceptions import PersonaError
from app.schemas.persona import (
    PersonaErrorResponse,
    PersonaGenerateRequest,
    PersonaProfileRead,
)
from app.services.persona import PersonaService, get_persona_service

router = APIRouter()


@router.post(
    "/generate",
    response_model=PersonaProfileRead,
    status_code=201,
    summary="Generate a personality profile",
    description=(
        "Retrieves stored memory chunks for the user, summarizes them into a "
        "compact context, sends the context to an LLM via OpenRouter, validates "
        "the structured JSON response, and stores the resulting personality profile. "
        "If a profile already exists, it is regenerated and updated."
    ),
    responses={
        404: {
            "model": PersonaErrorResponse,
            "description": "No memory chunks found for the user.",
        },
        422: {
            "model": PersonaErrorResponse,
            "description": "LLM returned an invalid or non-JSON response.",
        },
        502: {
            "model": PersonaErrorResponse,
            "description": "OpenRouter API failure.",
        },
        500: {
            "model": PersonaErrorResponse,
            "description": "Database or internal error.",
        },
    },
)
async def generate_persona(
    db: DbSession,
    current_user: CurrentUser,
    body: PersonaGenerateRequest | None = None,
    service: PersonaService = Depends(get_persona_service),
) -> PersonaProfileRead | JSONResponse:
    user_id = _resolve_user_id(current_user, body)
    try:
        return await service.generate_profile(db=db, user_id=user_id)
    except PersonaError as exc:
        await db.rollback()
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "error_code": exc.error_code},
        )


@router.get(
    "/{user_id}",
    response_model=PersonaProfileRead,
    summary="Get a personality profile",
    description="Retrieve the stored personality profile for a given user.",
    responses={
        404: {
            "model": PersonaErrorResponse,
            "description": "No personality profile found for this user.",
        },
    },
)
async def get_persona(
    user_id: UUID,
    db: DbSession,
    service: PersonaService = Depends(get_persona_service),
) -> PersonaProfileRead | JSONResponse:
    profile = await service.get_profile(db=db, user_id=user_id)
    if profile is None:
        return JSONResponse(
            status_code=404,
            content={
                "detail": f"No personality profile found for user {user_id}.",
                "error_code": "profile_not_found",
            },
        )
    return profile


def _resolve_user_id(
    current_user: CurrentUser,
    body: PersonaGenerateRequest | None,
) -> UUID:
    """Determine the user ID from the request body or authenticated user."""
    if body and body.user_id is not None:
        return body.user_id
    if current_user is not None:
        return current_user.id
    return settings.default_user_id
