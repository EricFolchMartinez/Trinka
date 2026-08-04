import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.challenge import MatchFormat
from app.models.challenge_instance import ChallengeInstanceStatus


class ParticipantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    player_id: uuid.UUID
    team_id: uuid.UUID
    side: str | None


class ChallengeInstanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    chest_instance_id: uuid.UUID
    challenge_id: uuid.UUID
    resolved_format: MatchFormat
    status: ChallengeInstanceStatus
    result: dict | None
    points_awarded: dict | None
    proposed_by: uuid.UUID | None
    confirmed_by: uuid.UUID | None
    created_at: datetime
    participants: list[ParticipantOut]


class ParticipantDetailOut(BaseModel):
    player_id: uuid.UUID
    player_name: str
    team_id: uuid.UUID
    team_name: str
    side: str | None


class ChallengeInstanceDetailOut(BaseModel):
    """Vista pensada para pintar la pantalla del reto de una sola petición."""

    id: uuid.UUID
    game_id: uuid.UUID
    chest_instance_id: uuid.UUID
    resolved_format: MatchFormat
    status: ChallengeInstanceStatus
    result: dict | None
    points_awarded: dict | None
    created_at: datetime

    challenge_id: uuid.UUID
    challenge_title: str
    challenge_description: str | None
    challenge_rarity: str
    pot: int

    participants: list[ParticipantDetailOut]
    proposed_by: uuid.UUID | None
    proposed_by_name: str | None
    confirmed_by: uuid.UUID | None
    confirmed_by_name: str | None


class ProposeResultIn(BaseModel):
    """El campo relevante depende del formato resuelto de la instancia:
    - equipo / 2v2: 'outcome' ('side_a' | 'side_b' | 'draw')
    - 1v1 doble: 'duel_outcomes' (2 elementos, mismos valores que 'outcome')
    - todos contra todos: 'ranking' (4 ids de jugador, del 1º al 4º puesto)

    Los 'side_a'/'side_b' de cada instancia se corresponden con el orden de
    `participants` devuelto al crearse el reto jugado.
    """

    outcome: str | None = None
    duel_outcomes: list[str] | None = None
    ranking: list[uuid.UUID] | None = Field(default=None, min_length=4, max_length=4)
