import uuid
from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import CreatedAtMixin, GUID, UUIDPKMixin


class TiebreakChestStatus(StrEnum):
    DISPONIBLE = "disponible"
    ABIERTO = "abierto"


class TiebreakChest(Base, UUIDPKMixin, CreatedAtMixin):
    """Cofre especial de desempate: mismo ritual de 4 toques que un cofre normal, pero
    sin rareza ni reto asociado. El resultado es 100%/0% entre los 2 equipos de la
    partida, sin empate posible, y se decide únicamente al completar el 4º toque."""

    __tablename__ = "tiebreak_chests"

    game_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("games.id"), unique=True, nullable=False)
    status: Mapped[TiebreakChestStatus] = mapped_column(
        Enum(TiebreakChestStatus, native_enum=False, length=20),
        nullable=False,
        default=TiebreakChestStatus.DISPONIBLE,
    )
    taps_done: Mapped[int] = mapped_column(Integer(), nullable=False, default=0)
    winner_team_id: Mapped[uuid.UUID | None] = mapped_column(GUID(), ForeignKey("teams.id"), nullable=True)
