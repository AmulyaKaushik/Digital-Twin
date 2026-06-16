from sqlalchemy.ext.asyncio import AsyncSession

from app.models.twin import Twin


class TwinRepository:
    async def list(self, db: AsyncSession) -> list[Twin]:
        _ = db
        return []
