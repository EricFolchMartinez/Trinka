import logging
import uuid

from fastapi import APIRouter, HTTPException, Request, status

from app.core.deps import ChestServiceDep, CurrentMembership, GameServiceDep
from app.core.rate_limit import limiter
from app.schemas.challenge_instance import ChallengeInstanceOut
from app.schemas.chest import ChestOut, TapResultOut

logger = logging.getLogger("tripchest.chests")

router = APIRouter(tags=["chests"])


async def _game_for_member(game_id: uuid.UUID, membership, game_service: GameServiceDep):
    game = await game_service.get_game_or_404(game_id)
    if game.room_id != membership.room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Esta partida no pertenece a tu sala")
    return game


@router.get("/games/{game_id}/chests/mine", response_model=ChestOut)
async def get_my_chest(
    game_id: uuid.UUID, chest_service: ChestServiceDep, game_service: GameServiceDep, membership: CurrentMembership
) -> ChestOut:
    game = await _game_for_member(game_id, membership, game_service)
    chest = await chest_service.get_or_create_personal_chest(game, membership)
    return ChestOut.model_validate(chest)


@router.get("/games/{game_id}/chests/bonus", response_model=ChestOut)
async def get_bonus_chest(
    game_id: uuid.UUID, chest_service: ChestServiceDep, game_service: GameServiceDep, membership: CurrentMembership
) -> ChestOut:
    game = await _game_for_member(game_id, membership, game_service)
    chest = await chest_service.get_or_create_bonus_chest(game)
    return ChestOut.model_validate(chest)


@router.post("/chests/{chest_id}/reserve", response_model=ChestOut)
async def reserve_chest(
    chest_id: uuid.UUID, chest_service: ChestServiceDep, game_service: GameServiceDep, membership: CurrentMembership
) -> ChestOut:
    chest = await chest_service.get_chest_or_404(chest_id)
    await _game_for_member(chest.game_id, membership, game_service)

    chest = await chest_service.reserve_bonus_chest(chest_id, membership)
    logger.info("chest_reserved", extra={"chest_id": str(chest_id)})
    return ChestOut.model_validate(chest)


@router.post("/chests/{chest_id}/tap", response_model=TapResultOut)
@limiter.limit("30/minute")
async def tap_chest(
    chest_id: uuid.UUID,
    chest_service: ChestServiceDep,
    game_service: GameServiceDep,
    membership: CurrentMembership,
    request: Request,
) -> TapResultOut:
    chest = await chest_service.get_chest_or_404(chest_id)
    await _game_for_member(chest.game_id, membership, game_service)

    outcome = await chest_service.tap_chest(chest_id, membership)
    if outcome.challenge_instance is not None:
        logger.info(
            "chest_opened",
            extra={"chest_id": str(chest_id), "challenge_instance_id": str(outcome.challenge_instance.id)},
        )
    return TapResultOut(
        chest=ChestOut.model_validate(outcome.chest),
        leveled_up=outcome.leveled_up,
        challenge_instance=(
            ChallengeInstanceOut.model_validate(outcome.challenge_instance)
            if outcome.challenge_instance is not None
            else None
        ),
        pool_low=outcome.pool_low,
    )
