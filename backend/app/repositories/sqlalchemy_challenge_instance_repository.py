import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.challenge_instance import ChallengeInstance, ChallengeParticipant
from app.models.chest import ChestInstance
from app.models.score_ledger import ScoreboardType, ScoreLedger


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

    async def list_instances_for_game(self, game_id: uuid.UUID) -> list[ChallengeInstance]:
        result = await self._session.execute(
            select(ChallengeInstance)
            .join(ChestInstance, ChestInstance.id == ChallengeInstance.chest_instance_id)
            .where(ChestInstance.game_id == game_id)
            .options(selectinload(ChallengeInstance.participants))
            .order_by(ChallengeInstance.created_at.desc())
        )
        return list(result.scalars().all())

    async def add_ledger_entry(self, entry: ScoreLedger) -> ScoreLedger:
        self._session.add(entry)
        await self._session.flush()
        return entry

    async def sum_points_by_player(self, game_id: uuid.UUID) -> dict[uuid.UUID, int]:
        result = await self._session.execute(
            select(ScoreLedger.player_id, func.sum(ScoreLedger.points))
            .where(ScoreLedger.game_id == game_id, ScoreLedger.scoreboard == ScoreboardType.INDIVIDUAL)
            .group_by(ScoreLedger.player_id)
        )
        return {player_id: total for player_id, total in result.all()}

    async def sum_points_by_team(self, game_id: uuid.UUID) -> dict[uuid.UUID, int]:
        result = await self._session.execute(
            select(ScoreLedger.team_id, func.sum(ScoreLedger.points))
            .where(ScoreLedger.game_id == game_id, ScoreLedger.scoreboard == ScoreboardType.EQUIPO)
            .group_by(ScoreLedger.team_id)
        )
        return {team_id: total for team_id, total in result.all()}
