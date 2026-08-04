import uuid
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chest import ChestInstance, ChestType


class SqlAlchemyChestRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_chest(self, chest: ChestInstance) -> ChestInstance:
        self._session.add(chest)
        await self._session.flush()
        return chest

    async def get_chest_by_id(self, chest_id: uuid.UUID) -> ChestInstance | None:
        return await self._session.get(ChestInstance, chest_id)

    async def get_chest(
        self, game_id: uuid.UUID, chest_type: ChestType, chest_date: date, player_id: uuid.UUID | None
    ) -> ChestInstance | None:
        stmt = select(ChestInstance).where(
            ChestInstance.game_id == game_id,
            ChestInstance.type == chest_type,
            ChestInstance.chest_date == chest_date,
        )
        if player_id is not None:
            stmt = stmt.where(ChestInstance.player_id == player_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
