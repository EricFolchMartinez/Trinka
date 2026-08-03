import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.game import Game, Team


class SqlAlchemyGameRepository:
    """Implementación concreta de GameRepository sobre SQLAlchemy async."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_game(self, game: Game) -> Game:
        self._session.add(game)
        await self._session.flush()
        return game

    async def get_game_by_id(self, game_id: uuid.UUID) -> Game | None:
        result = await self._session.execute(
            select(Game).where(Game.id == game_id).options(selectinload(Game.teams))
        )
        return result.scalar_one_or_none()

    async def list_games_for_room(self, room_id: uuid.UUID) -> list[Game]:
        result = await self._session.execute(select(Game).where(Game.room_id == room_id))
        return list(result.scalars().all())

    async def add_team(self, team: Team) -> Team:
        self._session.add(team)
        await self._session.flush()
        return team
