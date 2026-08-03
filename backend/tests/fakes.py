import uuid

from app.models.room import Room, RoomMembership


class FakeRoomRepository:
    """Implementación en memoria de RoomRepository, usada para tests unitarios de servicios."""

    def __init__(self) -> None:
        self.rooms: dict[uuid.UUID, Room] = {}
        self.memberships: dict[uuid.UUID, RoomMembership] = {}

    async def add_room(self, room: Room) -> Room:
        if room.id is None:
            room.id = uuid.uuid4()
        self.rooms[room.id] = room
        return room

    async def add_membership(self, membership: RoomMembership) -> RoomMembership:
        if membership.id is None:
            membership.id = uuid.uuid4()
        self.memberships[membership.id] = membership
        return membership

    async def get_room_by_id(self, room_id: uuid.UUID) -> Room | None:
        return self.rooms.get(room_id)

    async def get_room_by_invite_code(self, invite_code: str) -> Room | None:
        return next((r for r in self.rooms.values() if r.invite_code == invite_code), None)

    async def get_membership_by_id(self, membership_id: uuid.UUID) -> RoomMembership | None:
        return self.memberships.get(membership_id)

    async def set_admin_player(self, room: Room, membership_id: uuid.UUID) -> Room:
        room.admin_player_id = membership_id
        return room
