import logging
import uuid

from fastapi import APIRouter, HTTPException, Request, status

from app.core.deps import CurrentMembership, RoomServiceDep
from app.core.rate_limit import limiter
from app.core.security import create_admin_token, create_player_token
from app.schemas.room import (
    AdminLogin,
    AdminTokenOut,
    JoinRoomOut,
    MembershipOut,
    RoomCreate,
    RoomJoin,
    RoomOut,
    RoomSummaryOut,
    RoomWithTokenOut,
)

logger = logging.getLogger("tripchest.rooms")

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.post("", response_model=RoomWithTokenOut, status_code=201)
async def create_room(payload: RoomCreate, room_service: RoomServiceDep) -> RoomWithTokenOut:
    room, membership = await room_service.create_room(
        name=payload.name,
        admin_display_name=payload.admin_display_name,
        admin_pin=payload.admin_pin,
    )
    logger.info("room_created", extra={"room_id": str(room.id)})
    return RoomWithTokenOut(
        room=RoomOut.model_validate(room),
        membership=MembershipOut.model_validate(membership),
        player_token=create_player_token(str(membership.id), str(room.id)),
        admin_token=create_admin_token(str(room.id)),
    )


@router.post("/{invite_code}/join", response_model=JoinRoomOut, status_code=201)
@limiter.limit("10/minute")
async def join_room(
    invite_code: str, payload: RoomJoin, room_service: RoomServiceDep, request: Request
) -> JoinRoomOut:
    room, membership = await room_service.join_room(
        invite_code=invite_code, display_name=payload.display_name
    )
    logger.info("room_joined", extra={"room_id": str(room.id)})
    return JoinRoomOut(
        room=RoomOut.model_validate(room),
        membership=MembershipOut.model_validate(membership),
        player_token=create_player_token(str(membership.id), str(room.id)),
    )


@router.get("/mine", response_model=RoomSummaryOut)
async def get_my_room(membership: CurrentMembership, room_service: RoomServiceDep) -> RoomSummaryOut:
    room = await room_service.get_room_or_404(membership.room_id)
    return RoomSummaryOut(
        room=RoomOut.model_validate(room),
        my_membership=MembershipOut.model_validate(membership),
    )


@router.get("/{room_id}/members", response_model=list[MembershipOut])
async def list_members(
    room_id: uuid.UUID, membership: CurrentMembership, room_service: RoomServiceDep
) -> list[MembershipOut]:
    if membership.room_id != room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Esta sala no es la tuya")
    members = await room_service.list_members(room_id)
    return [MembershipOut.model_validate(m) for m in members]


@router.post("/{room_id}/admin/login", response_model=AdminTokenOut)
@limiter.limit("5/minute")
async def admin_login(
    room_id: uuid.UUID, payload: AdminLogin, room_service: RoomServiceDep, request: Request
) -> AdminTokenOut:
    room = await room_service.authenticate_admin(room_id=room_id, admin_pin=payload.admin_pin)
    logger.info("admin_login", extra={"room_id": str(room.id)})
    return AdminTokenOut(admin_token=create_admin_token(str(room.id)))
