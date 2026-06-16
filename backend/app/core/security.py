from dataclasses import dataclass


@dataclass(frozen=True)
class AuthenticatedUser:
    id: str
    email: str | None = None


async def get_current_user_optional() -> AuthenticatedUser | None:
    """Authentication placeholder for future JWT/session validation."""
    return None
