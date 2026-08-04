import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tiebreak_chest import TiebreakChest


class SqlAlchemyTiebreakChestRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_chest(self, chest: TiebreakChest) -> TiebreakChest:
        self._session.add(chest)
        await self._session.flush()
        return chest

    async def get_chest_by_id(self, chest_id: uuid.UUID) -> TiebreakChest | None:
        return await self._session.get(TiebreakChest, chest_id)

    async def get_chest_for_game(self, game_id: uuid.UUID) -> TiebreakChest | None:
        result = await self._session.execute(select(TiebreakChest).where(TiebreakChest.game_id == game_id))
        return result.scalar_one_or_none()
