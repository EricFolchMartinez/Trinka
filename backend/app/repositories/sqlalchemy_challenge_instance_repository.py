import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.challenge_instance import ChallengeInstance, ChallengeParticipant
from app.models.score_ledger import ScoreLedger


class SqlAlchemyChallengeInstanceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_instance(self, instance: ChallengeInstance) -> ChallengeInstance:
        self._session.add(instance)
        await self._session.flush()
        return instance

    async def add_participant(self, participant: ChallengeParticipant) -> ChallengeParticipant:
        self._session.add(participant)
        await self._session.flush()
        return participant

    async def get_instance_by_id(self, instance_id: uuid.UUID) -> ChallengeInstance | None:
        result = await self._session.execute(
            select(ChallengeInstance)
            .where(ChallengeInstance.id == instance_id)
            .options(selectinload(ChallengeInstance.participants))
        )
        return result.scalar_one_or_none()

    async def add_ledger_entry(self, entry: ScoreLedger) -> ScoreLedger:
        self._session.add(entry)
        await self._session.flush()
        return entry
