import logging
import uuid

from fastapi import APIRouter, HTTPException, status

from app.core.deps import AdminForRoom, AdminTokenRoomId, ChallengeServiceDep, CurrentMembership
from app.schemas.challenge import ChallengeCreate, ChallengeOut, ChallengeUpdate

logger = logging.getLogger("tripchest.challenges")

router = APIRouter(tags=["challenges"])


@router.post("/rooms/{room_id}/challenges", response_model=ChallengeOut, status_code=201)
async def create_challenge(
    room_id: uuid.UUID, payload: ChallengeCreate, challenge_service: ChallengeServiceDep, _admin: AdminForRoom
) -> ChallengeOut:
    challenge = await challenge_service.create_challenge(
        room_id=room_id,
        title=payload.title,
        description=payload.description,
        rarity=payload.rarity,
        mode=payload.mode,
        enabled_formats=payload.enabled_formats,
    )
    logger.info("challenge_created", extra={"challenge_id": str(challenge.id), "room_id": str(room_id)})
    return ChallengeOut.from_model(challenge)


@router.get("/rooms/{room_id}/challenges", response_model=list[ChallengeOut])
async def list_challenges(
    room_id: uuid.UUID, challenge_service: ChallengeServiceDep, membership: CurrentMembership
) -> list[ChallengeOut]:
    if membership.room_id != room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Este catálogo no pertenece a tu sala")
    challenges = await challenge_service.list_challenges_for_room(room_id)
    return [ChallengeOut.from_model(c) for c in challenges]


@router.patch("/challenges/{challenge_id}", response_model=ChallengeOut)
async def update_challenge(
    challenge_id: uuid.UUID,
    payload: ChallengeUpdate,
    challenge_service: ChallengeServiceDep,
    admin_room_id: AdminTokenRoomId,
) -> ChallengeOut:
    challenge = await challenge_service.get_challenge_or_404(challenge_id)
    if challenge.room_id != admin_room_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "El token de administrador no corresponde a esta sala")

    if payload.title is not None:
        challenge.title = payload.title
    if payload.description is not None:
        challenge.description = payload.description
    if payload.active is not None:
        challenge.active = payload.active

    challenge = await challenge_service.save(challenge)
    logger.info("challenge_updated", extra={"challenge_id": str(challenge.id)})
    return ChallengeOut.from_model(challenge)
