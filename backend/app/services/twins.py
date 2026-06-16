from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import AuthenticatedUser
from app.repositories.twins import TwinRepository
from app.schemas.twins import TwinRead


class TwinService:
    def __init__(self, repository: TwinRepository) -> None:
        self.repository = repository

    async def list_twins(
        self,
        db: AsyncSession,
        current_user: AuthenticatedUser | None,
    ) -> list[TwinRead]:
        _ = current_user
        twins = await self.repository.list(db)
        return [TwinRead.model_validate(twin) for twin in twins]


def get_twin_service() -> TwinService:
    return TwinService(repository=TwinRepository())
