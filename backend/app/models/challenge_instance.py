import uuid
from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import CreatedAtMixin, GUID, UUIDPKMixin
from app.models.challenge import MatchFormat


class ChallengeInstanceStatus(StrEnum):
    PENDIENTE_RESULTADO = "pendiente_resultado"
    PENDIENTE_CONFIRMACION = "pendiente_confirmacion"
    CONFIRMADO = "confirmado"


class ChallengeInstance(Base, UUIDPKMixin, CreatedAtMixin):
    __tablename__ = "challenge_instances"

    chest_instance_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("chest_instances.id"), unique=True, nullable=False
    )
    challenge_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("challenges.id"), nullable=False)
    resolved_format: Mapped[MatchFormat] = mapped_column(
        Enum(MatchFormat, native_enum=False, length=20), nullable=False
    )
    status: Mapped[ChallengeInstanceStatus] = mapped_column(
        Enum(ChallengeInstanceStatus, native_enum=False, length=30),
        nullable=False,
        default=ChallengeInstanceStatus.PENDIENTE_RESULTADO,
    )
    # Forma polimórfica según el formato resuelto (outcome de 2 bandos, 2 duelos, o ranking).
    result: Mapped[dict | None] = mapped_column(JSON(), nullable=True)
    # Desglose {"players": {membership_id: puntos}, "teams": {team_id: puntos}}.
    points_awarded: Mapped[dict | None] = mapped_column(JSON(), nullable=True)
    proposed_by: Mapped[uuid.UUID | None] = mapped_column(
        GUID(), ForeignKey("room_memberships.id"), nullable=True
    )
    confirmed_by: Mapped[uuid.UUID | None] = mapped_column(
        GUID(), ForeignKey("room_memberships.id"), nullable=True
    )

    participants: Mapped[list["ChallengeParticipant"]] = relationship(
        back_populates="challenge_instance", cascade="all, delete-orphan"
    )


class ChallengeParticipant(Base, UUIDPKMixin):
    __tablename__ = "challenge_participants"

    challenge_instance_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("challenge_instances.id"), nullable=False
    )
    player_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("room_memberships.id"), nullable=False)
    team_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("teams.id"), nullable=False)
    # Bando dentro del reto jugado: "team_a"/"team_b" (equipo/2v2), "duel_1_a".."duel_2_b" (1v1
    # doble), o NULL para "todos contra todos" (el ranking se guarda en ChallengeInstance.result).
    side: Mapped[str | None] = mapped_column(String(20), nullable=True)

    challenge_instance: Mapped["ChallengeInstance"] = relationship(back_populates="participants")
