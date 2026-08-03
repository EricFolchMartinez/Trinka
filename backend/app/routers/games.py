import logging
import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.deps import AdminForRoom, AdminTokenRoomId, CurrentMembership, GameServiceDep
from app.schemas.game import GameCreate, GameDetailOut, GameOut, TeamCreate, TeamOut

logger = logging.getLogger("tripchest.games")

router = APIRouter(tags=["games"])


@router.post("/rooms/{room_id}/games", response_model=GameOut, status_code=201)
async def create_game(
    room_id: uuid.UUID, payload: GameCreate, game_service: GameServiceDep, _admin: AdminForRoom
) -> GameOut:
    game = await game_service.create_game(room_id=room_id, name=payload.name, timezone=payload.timezone)
    logger.info("game_created", extra={"game_id": str(game.id), "room_id": str(room_id)})
    return GameOut.model_validate(game)


@router.get("/games/{game_id}", response_model=GameDetailOut)
async def get_game(
    game_id: uuid.UUID, game_service: GameServiceDep, membership: CurrentMembership
) -> GameDetailOut:
    game = await game_service.get_game_or_404(game_id)
    if game.room_id != membership.room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Esta partida no pertenece a tu sala")
    return GameDetailOut.model_validate(game)


@router.post("/games/{game_id}/teams", response_model=TeamOut, status_code=201)
async def create_team(
    game_id: uuid.UUID,
    payload: TeamCreate,
    game_service: GameServiceDep,
    admin_room_id: AdminTokenRoomId,
) -> TeamOut:
    game = await game_service.get_game_or_404(game_id)
    if game.room_id != admin_room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "El token de administrador no corresponde a esta sala")

    team = await game_service.create_team(
        game=game, name=payload.name, member_1_id=payload.member_1_id, member_2_id=payload.member_2_id
    )
    logger.info("team_created", extra={"team_id": str(team.id), "game_id": str(game_id)})
    return TeamOut.model_validate(team)
