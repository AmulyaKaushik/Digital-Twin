from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class AuthenticatedUser:
    id: UUID
    email: str | None = None


async def get_current_user_optional() -> AuthenticatedUser | None:
    """Authentication placeholder for future JWT/session validation."""
    return None
