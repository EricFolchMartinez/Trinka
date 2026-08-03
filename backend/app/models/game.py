import uuid
from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import CreatedAtMixin, GUID, UUIDPKMixin


class GameStatus(StrEnum):
    ACTIVE = "active"
    FINISHED = "finished"


class Game(Base, UUIDPKMixin, CreatedAtMixin):
    __tablename__ = "games"

    room_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("rooms.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="Europe/Madrid")
    status: Mapped[GameStatus] = mapped_column(
        Enum(GameStatus, native_enum=False, length=20), nullable=False, default=GameStatus.ACTIVE
    )

    teams: Mapped[list["Team"]] = relationship(back_populates="game", cascade="all, delete-orphan")


class Team(Base, UUIDPKMixin, CreatedAtMixin):
    __tablename__ = "teams"

    game_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("games.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    member_1_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("room_memberships.id"), nullable=False)
    member_2_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("room_memberships.id"), nullable=False)

    game: Mapped["Game"] = relationship(back_populates="teams")
