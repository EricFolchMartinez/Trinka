import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.challenge import Challenge, ChallengeEnabledFormat, Rarity
from app.models.challenge_instance import ChallengeInstance
from app.models.chest import ChestInstance


class SqlAlchemyChallengeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_challenge(self, challenge: Challenge) -> Challenge:
        self._session.add(challenge)
        await self._session.flush()
        return challenge

    async def add_enabled_format(self, enabled_format: ChallengeEnabledFormat) -> ChallengeEnabledFormat:
        self._session.add(enabled_format)
        await self._session.flush()
        return enabled_format

    async def get_challenge_by_id(self, challenge_id: uuid.UUID) -> Challenge | None:
        result = await self._session.execute(
            select(Challenge).where(Challenge.id == challenge_id).options(selectinload(Challenge.enabled_formats))
        )
        return result.scalar_one_or_none()

    async def list_challenges_for_room(self, room_id: uuid.UUID) -> list[Challenge]:
        result = await self._session.execute(
            select(Challenge).where(Challenge.room_id == room_id).options(selectinload(Challenge.enabled_formats))
        )
        return list(result.scalars().all())

    async def get_played_challenge_ids_for_game(self, game_id: uuid.UUID) -> set[uuid.UUID]:
        result = await self._session.execute(
            select(ChallengeInstance.challenge_id)
            .join(ChestInstance, ChestInstance.id == ChallengeInstance.chest_instance_id)
            .where(ChestInstance.game_id == game_id)
        )
        return set(result.scalars().all())

    async def list_active_challenges_by_rarity(self, room_id: uuid.UUID, rarity: Rarity) -> list[Challenge]:
        result = await self._session.execute(
            select(Challenge)
            .where(Challenge.room_id == room_id, Challenge.rarity == rarity, Challenge.active.is_(True))
            .options(selectinload(Challenge.enabled_formats))
        )
        return list(result.scalars().all())
