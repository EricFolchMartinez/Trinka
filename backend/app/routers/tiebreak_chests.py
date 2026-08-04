import logging
import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.deps import CurrentMembership, GameServiceDep, TiebreakServiceDep
from app.schemas.tiebreak_chest import TiebreakChestOut

logger = logging.getLogger("tripchest.tiebreak_chests")

router = APIRouter(tags=["tiebreak-chests"])


@router.get("/games/{game_id}/tiebreak-chest", response_model=TiebreakChestOut)
async def get_tiebreak_chest(
    game_id: uuid.UUID, tiebreak_service: TiebreakServiceDep, game_service: GameServiceDep, membership: CurrentMembership
) -> TiebreakChestOut:
    game = await game_service.get_game_or_404(game_id)
    if game.room_id != membership.room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Esta partida no pertenece a tu sala")

    chest = await tiebreak_service.get_or_create(game)
    return TiebreakChestOut.model_validate(chest)


@router.post("/tiebreak-chests/{chest_id}/tap", response_model=TiebreakChestOut)
async def tap_tiebreak_chest(
    chest_id: uuid.UUID, tiebreak_service: TiebreakServiceDep, game_service: GameServiceDep, membership: CurrentMembership
) -> TiebreakChestOut:
    chest = await tiebreak_service.get_chest_or_404(chest_id)
    game = await game_service.get_game_or_404(chest.game_id)
    if game.room_id != membership.room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Esta partida no pertenece a tu sala")

    chest = await tiebreak_service.tap(chest_id)
    if chest.winner_team_id is not None:
        logger.info("tiebreak_resolved", extra={"chest_id": str(chest_id), "winner_team_id": str(chest.winner_team_id)})
    return TiebreakChestOut.model_validate(chest)
