import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.challenge import Challenge, ChallengeMode, MatchFormat, Rarity


class ChallengeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    rarity: Rarity
    mode: ChallengeMode
    enabled_formats: list[MatchFormat] = Field(default_factory=list)


class ChallengeUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    active: bool | None = None


class ChallengeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    room_id: uuid.UUID
    title: str
    description: str | None
    rarity: Rarity
    mode: ChallengeMode
    active: bool
    created_at: datetime
    enabled_formats: list[MatchFormat]

    @classmethod
    def from_model(cls, challenge: Challenge) -> "ChallengeOut":
        return cls(
            id=challenge.id,
            room_id=challenge.room_id,
            title=challenge.title,
            description=challenge.description,
            rarity=challenge.rarity,
            mode=challenge.mode,
            active=challenge.active,
            created_at=challenge.created_at,
            enabled_formats=[ef.format for ef in challenge.enabled_formats],
        )
