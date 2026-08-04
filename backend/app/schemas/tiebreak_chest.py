import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.tiebreak_chest import TiebreakChestStatus


class TiebreakChestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    game_id: uuid.UUID
    status: TiebreakChestStatus
    taps_done: int
    winner_team_id: uuid.UUID | None
    created_at: datetime
