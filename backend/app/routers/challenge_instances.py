import logging
import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.deps import ChallengeInstanceServiceDep, CurrentMembership, GameServiceDep
from app.schemas.challenge_instance import (
    ChallengeInstanceDetailOut,
    ChallengeInstanceOut,
    ParticipantDetailOut,
    ProposeResultIn,
)
from app.services.challenge_instance_service import ChallengeInstanceView

logger = logging.getLogger("tripchest.challenge_instances")

router = APIRouter(tags=["challenge-instances"])


def _to_detail(view: ChallengeInstanceView) -> ChallengeInstanceDetailOut:
    instance = view.instance
    return ChallengeInstanceDetailOut(
        id=instance.id,
        game_id=view.game_id,
        chest_instance_id=instance.chest_instance_id,
        resolved_format=instance.resolved_format,
        status=instance.status,
        result=instance.result,
        points_awarded=instance.points_awarded,
        created_at=instance.created_at,
        challenge_id=view.challenge.id,
        challenge_title=view.challenge.title,
        challenge_description=view.challenge.description,
        challenge_rarity=view.challenge.rarity.value,
        pot=view.pot,
        participants=[
            ParticipantDetailOut(
                player_id=p.player_id,
                player_name=p.player_name,
                team_id=p.team_id,
                team_name=p.team_name,
                side=p.side,
            )
            for p in view.participants
        ],
        proposed_by=instance.proposed_by,
        proposed_by_name=view.proposed_by_name,
        confirmed_by=instance.confirmed_by,
        confirmed_by_name=view.confirmed_by_name,
    )


async def _assert_same_room(view: ChallengeInstanceView, membership, game_service: GameServiceDep) -> None:
    game = await game_service.get_game_or_404(view.game_id)
    if game.room_id != membership.room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Este reto no pertenece a tu sala")


@router.get("/challenge-instances/{instance_id}", response_model=ChallengeInstanceDetailOut)
async def get_challenge_instance(
    instance_id: uuid.UUID,
    instance_service: ChallengeInstanceServiceDep,
    game_service: GameServiceDep,
    membership: CurrentMembership,
) -> ChallengeInstanceDetailOut:
    view = await instance_service.get_instance_view(instance_id)
    await _assert_same_room(view, membership, game_service)
    return _to_detail(view)


@router.get("/games/{game_id}/challenge-instances", response_model=list[ChallengeInstanceDetailOut])
async def list_challenge_instances(
    game_id: uuid.UUID,
    instance_service: ChallengeInstanceServiceDep,
    game_service: GameServiceDep,
    membership: CurrentMembership,
) -> list[ChallengeInstanceDetailOut]:
    game = await game_service.get_game_or_404(game_id)
    if game.room_id != membership.room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Esta partida no pertenece a tu sala")

    views = await instance_service.list_instance_views_for_game(game_id)
    return [_to_detail(v) for v in views]


@router.post("/challenge-instances/{instance_id}/propose-result", response_model=ChallengeInstanceOut)
async def propose_result(
    instance_id: uuid.UUID,
    payload: ProposeResultIn,
    instance_service: ChallengeInstanceServiceDep,
    membership: CurrentMembership,
) -> ChallengeInstanceOut:
    instance = await instance_service.propose_result(
        instance_id=instance_id, proposer=membership, payload=payload
    )
    logger.info("result_proposed", extra={"challenge_instance_id": str(instance_id)})
    return ChallengeInstanceOut.model_validate(instance)


@router.post("/challenge-instances/{instance_id}/confirm-result", response_model=ChallengeInstanceOut)
async def confirm_result(
    instance_id: uuid.UUID,
    instance_service: ChallengeInstanceServiceDep,
    membership: CurrentMembership,
) -> ChallengeInstanceOut:
    instance = await instance_service.confirm_result(instance_id=instance_id, confirmer=membership)
    logger.info("result_confirmed", extra={"challenge_instance_id": str(instance_id)})
    return ChallengeInstanceOut.model_validate(instance)
