import pytest

from app.core.security import verify_pin
from app.services.exceptions import InvalidAdminPinError, InvalidInviteCodeError
from app.services.room_service import RoomService
from tests.fakes import FakeRoomRepository


@pytest.fixture
def room_service() -> RoomService:
    return RoomService(FakeRoomRepository())


async def test_create_room_sets_admin_as_first_membership(room_service: RoomService) -> None:
    room, membership = await room_service.create_room(
        name="Viaje Costa Brava", admin_display_name="Eric", admin_pin="1234"
    )

    assert room.admin_player_id == membership.id
    assert membership.display_name == "Eric"


async def test_create_room_never_stores_plaintext_pin(room_service: RoomService) -> None:
    room, _ = await room_service.create_room(
        name="Viaje Costa Brava", admin_display_name="Eric", admin_pin="1234"
    )

    assert room.admin_pin_hash != "1234"
    assert verify_pin("1234", room.admin_pin_hash)
    assert not verify_pin("0000", room.admin_pin_hash)


async def test_join_room_with_unknown_code_raises(room_service: RoomService) -> None:
    with pytest.raises(InvalidInviteCodeError):
        await room_service.join_room(invite_code="ZZZZZZ", display_name="Marta")


async def test_join_room_creates_independent_membership(room_service: RoomService) -> None:
    room, admin_membership = await room_service.create_room(
        name="Viaje Costa Brava", admin_display_name="Eric", admin_pin="1234"
    )

    _, membership = await room_service.join_room(invite_code=room.invite_code, display_name="Marta")

    assert membership.room_id == room.id
    assert membership.id != admin_membership.id


async def test_authenticate_admin_rejects_wrong_pin(room_service: RoomService) -> None:
    room, _ = await room_service.create_room(
        name="Viaje Costa Brava", admin_display_name="Eric", admin_pin="1234"
    )

    with pytest.raises(InvalidAdminPinError):
        await room_service.authenticate_admin(room_id=room.id, admin_pin="0000")

    authenticated = await room_service.authenticate_admin(room_id=room.id, admin_pin="1234")
    assert authenticated.id == room.id
