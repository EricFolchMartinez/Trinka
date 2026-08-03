import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.base import CreatedAtMixin, GUID, UUIDPKMixin


class Room(Base, UUIDPKMixin, CreatedAtMixin):
    __tablename__ = "rooms"

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    invite_code: Mapped[str] = mapped_column(String(12), unique=True, index=True, nullable=False)
    admin_pin_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Referencia diferida (ALTER) para romper la dependencia circular Room <-> RoomMembership.
    admin_player_id: Mapped[uuid.UUID | None] = mapped_column(
        GUID(),
        ForeignKey("room_memberships.id", use_alter=True, name="fk_rooms_admin_player_id"),
        nullable=True,
    )

    memberships: Mapped[list["RoomMembership"]] = relationship(
        back_populates="room",
        cascade="all, delete-orphan",
        foreign_keys="RoomMembership.room_id",
    )


class RoomMembership(Base, UUIDPKMixin, CreatedAtMixin):
    __tablename__ = "room_memberships"

    room_id: Mapped[uuid.UUID] = mapped_column(GUID(), ForeignKey("rooms.id"), nullable=False)
    display_name: Mapped[str] = mapped_column(String(80), nullable=False)

    room: Mapped["Room"] = relationship(back_populates="memberships", foreign_keys=[room_id])
