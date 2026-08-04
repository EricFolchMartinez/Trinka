import logging
import uuid

from fastapi import APIRouter

from app.core.deps import ChallengeInstanceServiceDep, CurrentMembership
from app.schemas.challenge_instance import ChallengeInstanceOut, ProposeResultIn

logger = logging.getLogger("tripchest.challenge_instances")

router = APIRouter(prefix="/challenge-instances", tags=["challenge-instances"])


@router.post("/{instance_id}/propose-result", response_model=ChallengeInstanceOut)
async def propose_result(
    instance_id: uuid.UUID,
    payload: ProposeResultIn,
    instance_service: ChallengeInstanceServiceDep,
    membership: CurrentMembership,
) -> ChallengeInstanceOut:
    instance = await instance_service.propose_result(instance_id=instance_id, proposer=membership, payload=payload)
    logger.info("result_proposed", extra={"challenge_instance_id": str(instance_id)})
    return ChallengeInstanceOut.model_validate(instance)


@router.post("/{instance_id}/confirm-result", response_model=ChallengeInstanceOut)
async def confirm_result(
    instance_id: uuid.UUID, instance_service: ChallengeInstanceServiceDep, membership: CurrentMembership
) -> ChallengeInstanceOut:
    instance = await instance_service.confirm_result(instance_id=instance_id, confirmer=membership)
    logger.info("result_confirmed", extra={"challenge_instance_id": str(instance_id)})
    return ChallengeInstanceOut.model_validate(instance)
