from app.core.security import generate_invite_code, hash_pin, verify_pin
from app.models.room import Room, RoomMembership
from app.repositories.protocols import RoomRepository
from app.services.exceptions import (
    InvalidAdminPinError,
    InvalidInviteCodeError,
    MembershipNotFoundError,
    RoomNotFoundError,
)

_MAX_INVITE_CODE_ATTEMPTS = 10


class RoomService:
    def __init__(self, room_repo: RoomRepository) -> None:
        self._room_repo = room_repo

    async def create_room(
        self, *, name: str, admin_display_name: str, admin_pin: str
    ) -> tuple[Room, RoomMembership]:
        invite_code = await self._generate_unique_invite_code()
        room = Room(name=name, invite_code=invite_code, admin_pin_hash=hash_pin(admin_pin))
        room = await self._room_repo.add_room(room)

        membership = RoomMembership(room_id=room.id, display_name=admin_display_name)
        membership = await self._room_repo.add_membership(membership)

        room = await self._room_repo.set_admin_player(room, membership.id)
        return room, membership

    async def join_room(self, *, invite_code: str, display_name: str) -> tuple[Room, RoomMembership]:
        room = await self._room_repo.get_room_by_invite_code(invite_code.upper())
        if room is None:
            raise InvalidInviteCodeError(f"No existe ninguna sala con el código {invite_code!r}")

        membership = RoomMembership(room_id=room.id, display_name=display_name)
        membership = await self._room_repo.add_membership(membership)
        return room, membership

    async def get_room_or_404(self, room_id) -> Room:
        room = await self._room_repo.get_room_by_id(room_id)
        if room is None:
            raise RoomNotFoundError(f"Sala {room_id} no encontrada")
        return room

    async def get_membership_or_404(self, membership_id) -> RoomMembership:
        membership = await self._room_repo.get_membership_by_id(membership_id)
        if membership is None:
            raise MembershipNotFoundError(f"Jugador {membership_id} no encontrado")
        return membership

    async def list_members(self, room_id) -> list[RoomMembership]:
        return await self._room_repo.list_memberships_for_room(room_id)

    async def authenticate_admin(self, *, room_id, admin_pin: str) -> Room:
        room = await self.get_room_or_404(room_id)
        if not verify_pin(admin_pin, room.admin_pin_hash):
            raise InvalidAdminPinError("PIN de administrador incorrecto")
        return room

    async def _generate_unique_invite_code(self) -> str:
        for _ in range(_MAX_INVITE_CODE_ATTEMPTS):
            code = generate_invite_code()
            if await self._room_repo.get_room_by_invite_code(code) is None:
                return code
        raise RuntimeError("No se pudo generar un código de invitación único")
