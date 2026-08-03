import uuid
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.security import TokenScope, decode_token
from app.models.room import RoomMembership
from app.repositories.protocols import GameRepository, RoomRepository
from app.repositories.sqlalchemy_game_repository import SqlAlchemyGameRepository
from app.repositories.sqlalchemy_room_repository import SqlAlchemyRoomRepository
from app.services.game_service import GameService
from app.services.room_service import RoomService

DbSession = Annotated[AsyncSession, Depends(get_db)]

_bearer_scheme = HTTPBearer(auto_error=False)


def get_room_repository(session: DbSession) -> RoomRepository:
    return SqlAlchemyRoomRepository(session)


def get_game_repository(session: DbSession) -> GameRepository:
    return SqlAlchemyGameRepository(session)


RoomRepoDep = Annotated[RoomRepository, Depends(get_room_repository)]
GameRepoDep = Annotated[GameRepository, Depends(get_game_repository)]


def get_room_service(room_repo: RoomRepoDep) -> RoomService:
    return RoomService(room_repo)


def get_game_service(game_repo: GameRepoDep, room_repo: RoomRepoDep) -> GameService:
    return GameService(game_repo, room_repo)


RoomServiceDep = Annotated[RoomService, Depends(get_room_service)]
GameServiceDep = Annotated[GameService, Depends(get_game_service)]


def _decode_or_401(credentials: HTTPAuthorizationCredentials | None) -> dict:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Falta token de autenticación")
    try:
        return decode_token(credentials.credentials)
    except jwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido o expirado") from exc


async def get_current_membership(
    room_repo: RoomRepoDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)] = None,
) -> RoomMembership:
    payload = _decode_or_401(credentials)
    if payload.get("scope") != TokenScope.PLAYER:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Se requiere un token de jugador")

    membership = await room_repo.get_membership_by_id(uuid.UUID(payload["membership_id"]))
    if membership is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "El jugador de este token ya no existe")
    return membership


CurrentMembership = Annotated[RoomMembership, Depends(get_current_membership)]


async def get_admin_token_room_id(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)] = None,
) -> uuid.UUID:
    payload = _decode_or_401(credentials)
    if payload.get("scope") != TokenScope.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Se requiere un token de administrador")
    return uuid.UUID(payload["room_id"])


AdminTokenRoomId = Annotated[uuid.UUID, Depends(get_admin_token_room_id)]


async def require_admin_for_room(room_id: uuid.UUID, admin_room_id: AdminTokenRoomId) -> uuid.UUID:
    if admin_room_id != room_id:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "El token de administrador no corresponde a esta sala"
        )
    return room_id


AdminForRoom = Annotated[uuid.UUID, Depends(require_admin_for_room)]
