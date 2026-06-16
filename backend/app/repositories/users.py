from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    async def get_by_id(self, db: AsyncSession, user_id: UUID) -> User | None:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def ensure_user(self, db: AsyncSession, user_id: UUID, email: str) -> User:
        user = await self.get_by_id(db, user_id)
        if user is not None:
            return user

        user = User(id=user_id, email=email)
        db.add(user)
        await db.flush()
        return user
