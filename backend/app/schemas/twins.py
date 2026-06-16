from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TwinRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    display_name: str
    owner_id: UUID
    created_at: datetime
