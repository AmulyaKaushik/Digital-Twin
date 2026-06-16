from fastapi import APIRouter, Depends

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.twins import TwinRead
from app.services.twins import TwinService, get_twin_service

router = APIRouter()


@router.get("", response_model=list[TwinRead])
async def list_twins(
    db: DbSession,
    current_user: CurrentUser,
    service: TwinService = Depends(get_twin_service),
) -> list[TwinRead]:
    return await service.list_twins(db=db, current_user=current_user)
