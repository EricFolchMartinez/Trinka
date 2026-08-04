import uuid
from datetime import date
from enum import StrEnum

from sqlalchemy import Date, Enum, ForeignKey, Index, Integer, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.base import CreatedAtMixin, GUID, UUIDPKMixin
from app.models.challenge import Rarity


class ChestType(StrEnum):
    PERSONAL = "personal"
    BONUS = "bonus"


class ChestStatus(StrEnum):
    DISPONIBLE = "disponible"
    RESERVADO = "reservado"
    ABIERTO = "abierto"


class ChestInstance(Base, UUIDPKMixin, CreatedAtMixin):
    __tablename__ = "chest_instances"
    __table_args__ = (
        # Un cofre personal por jugador y día. Los cofres bonus (player_id NULL en el
        # momento de crearse) no quedan cubiertos por esta constraint porque SQL trata
        # cada NULL como distinto; su unicidad la garantiza el "get-or-create" del
        # servicio, reforzado por el índice parcial de abajo (Postgres y SQLite admiten
        # WHERE en índices; se declara para ambos dialectos explícitamente).
        UniqueConstraint("game_id", "type", "chest_date", "player_id", name="uq_chest_per_player_day"),
        Index(
            "ix_chest_bonus_unique_per_day",
            "game_id",
            "chest_date",
            unique=True,
            postgresql_where=text("type = 'bonus'"),
            sqlite_where=text("type = 'bonus'"),
        ),
    )

    game_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("games.id"), nullable=False)
    type: Mapped[ChestType] = mapped_column(Enum(ChestType, native_enum=False, length=20), nullable=False)
    player_id: Mapped[uuid.UUID | None] = mapped_column(
        GUID(), ForeignKey("room_memberships.id"), nullable=True
    )
    chest_date: Mapped[date] = mapped_column(Date(), nullable=False)
    status: Mapped[ChestStatus] = mapped_column(
        Enum(ChestStatus, native_enum=False, length=20), nullable=False, default=ChestStatus.DISPONIBLE
    )
    current_level: Mapped[Rarity] = mapped_column(
        Enum(Rarity, native_enum=False, length=20), nullable=False, default=Rarity.COMUN
    )
    taps_done: Mapped[int] = mapped_column(Integer(), nullable=False, default=0)
