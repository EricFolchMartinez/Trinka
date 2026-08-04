import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.models.challenge import Rarity
from app.models.chest import ChestStatus, ChestType
from app.schemas.challenge_instance import ChallengeInstanceOut


class ChestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    game_id: uuid.UUID
    type: ChestType
    player_id: uuid.UUID | None
    chest_date: date
    status: ChestStatus
    current_level: Rarity
    taps_done: int
    created_at: datetime


class TapResultOut(BaseModel):
    chest: ChestOut
    leveled_up: bool
    challenge_instance: ChallengeInstanceOut | None = None
    pool_low: bool = False
