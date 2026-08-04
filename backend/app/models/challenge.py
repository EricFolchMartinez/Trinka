import uuid
from enum import StrEnum

from sqlalchemy import Boolean, Enum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import CreatedAtMixin, GUID, UUIDPKMixin


class Rarity(StrEnum):
    COMUN = "comun"
    RARO = "raro"
    EPICO = "epico"
    LEGENDARIO = "legendario"
    MITICO = "mitico"


# Orden ascendente de rareza; el índice se usa para progresar el nivel de un cofre.
RARITY_ORDER: tuple[Rarity, ...] = (
    Rarity.COMUN,
    Rarity.RARO,
    Rarity.EPICO,
    Rarity.LEGENDARIO,
    Rarity.MITICO,
)

POT_BASE_BY_RARITY: dict[Rarity, int] = {
    Rarity.COMUN: 5,
    Rarity.RARO: 10,
    Rarity.EPICO: 20,
    Rarity.LEGENDARIO: 35,
    Rarity.MITICO: 60,
}


class ChallengeMode(StrEnum):
    EQUIPO = "equipo"
    INDIVIDUAL = "individual"


class MatchFormat(StrEnum):
    """Formato de resolución de un reto jugado. EQUIPO es el único válido para retos de
    modo 'equipo'; los otros tres solo pueden habilitarse en retos de modo 'individual'."""

    EQUIPO = "equipo"
    UNO_VS_UNO = "1v1"
    DOS_VS_DOS = "2v2"
    TODOS_CONTRA_TODOS = "ffa"


INDIVIDUAL_FORMATS: tuple[MatchFormat, ...] = (
    MatchFormat.UNO_VS_UNO,
    MatchFormat.DOS_VS_DOS,
    MatchFormat.TODOS_CONTRA_TODOS,
)


class Challenge(Base, UUIDPKMixin, CreatedAtMixin):
    __tablename__ = "challenges"

    room_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("rooms.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    rarity: Mapped[Rarity] = mapped_column(Enum(Rarity, native_enum=False, length=20), nullable=False)
    mode: Mapped[ChallengeMode] = mapped_column(
        Enum(ChallengeMode, native_enum=False, length=20), nullable=False
    )
    active: Mapped[bool] = mapped_column(Boolean(), nullable=False, default=True)

    enabled_formats: Mapped[list["ChallengeEnabledFormat"]] = relationship(
        back_populates="challenge", cascade="all, delete-orphan"
    )


class ChallengeEnabledFormat(Base, UUIDPKMixin):
    __tablename__ = "challenge_enabled_formats"
    __table_args__ = (UniqueConstraint("challenge_id", "format", name="uq_challenge_format"),)

    challenge_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("challenges.id"), nullable=False)
    format: Mapped[MatchFormat] = mapped_column(
        Enum(MatchFormat, native_enum=False, length=20), nullable=False
    )

    challenge: Mapped["Challenge"] = relationship(back_populates="enabled_formats")
