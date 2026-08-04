import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.room import Room, RoomMembership


class SqlAlchemyRoomRepository:
    """Implementación concreta de RoomRepository sobre SQLAlchemy async."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_room(self, room: Room) -> Room:
        self._session.add(room)
        await self._session.flush()
        return room

    async def add_membership(self, membership: RoomMembership) -> RoomMembership:
        self._session.add(membership)
        await self._session.flush()
        return membership

    async def get_room_by_id(self, room_id: uuid.UUID) -> Room | None:
        return await self._session.get(Room, room_id)

    async def get_room_by_invite_code(self, invite_code: str) -> Room | None:
        result = await self._session.execute(select(Room).where(Room.invite_code == invite_code))
        return result.scalar_one_or_none()

    async def get_membership_by_id(self, membership_id: uuid.UUID) -> RoomMembership | None:
        return await self._session.get(RoomMembership, membership_id)

    async def set_admin_player(self, room: Room, membership_id: uuid.UUID) -> Room:
        room.admin_player_id = membership_id
        await self._session.flush()
        return room

    async def list_memberships_for_room(self, room_id: uuid.UUID) -> list[RoomMembership]:
        result = await self._session.execute(
            select(RoomMembership).where(RoomMembership.room_id == room_id).order_by(RoomMembership.created_at)
        )
        return list(result.scalars().all())
