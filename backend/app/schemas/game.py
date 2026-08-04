import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.game import GameStatus
from app.schemas.scoreboard import ScoreboardEntry


class GameCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    timezone: str = Field(default="Europe/Madrid", max_length=64)


class TeamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    member_1_id: uuid.UUID
    member_2_id: uuid.UUID


class GameOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    room_id: uuid.UUID
    name: str
    timezone: str
    status: GameStatus
    created_at: datetime


class GameDetailOut(GameOut):
    teams: list[TeamOut] = []
    individual_scoreboard: list[ScoreboardEntry] = []
    team_scoreboard: list[ScoreboardEntry] = []


class TeamCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    member_1_id: uuid.UUID
    member_2_id: uuid.UUID
