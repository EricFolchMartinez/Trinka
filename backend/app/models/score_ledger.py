import uuid
from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import CreatedAtMixin, GUID, UUIDPKMixin


class ScoreboardType(StrEnum):
    INDIVIDUAL = "individual"
    EQUIPO = "equipo"


class ScoreLedger(Base, UUIDPKMixin, CreatedAtMixin):
    """Registro histórico append-only: los marcadores se calculan siempre como SUM(points),
    nunca se sobrescribe una puntuación existente."""

    __tablename__ = "score_ledger"

    game_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("games.id"), nullable=False)
    challenge_instance_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("challenge_instances.id"), nullable=False
    )
    scoreboard: Mapped[ScoreboardType] = mapped_column(
        Enum(ScoreboardType, native_enum=False, length=20), nullable=False
    )
    player_id: Mapped[uuid.UUID | None] = mapped_column(
        GUID(), ForeignKey("room_memberships.id"), nullable=True
    )
    team_id: Mapped[uuid.UUID | None] = mapped_column(GUID(), ForeignKey("teams.id"), nullable=True)
    points: Mapped[int] = mapped_column(Integer(), nullable=False)
