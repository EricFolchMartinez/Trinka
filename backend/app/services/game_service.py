import uuid

from app.models.game import Game, Team
from app.repositories.protocols import GameRepository, RoomRepository
from app.services.exceptions import GameNotFoundError, InvalidTeamMembersError


class GameService:
    def __init__(self, game_repo: GameRepository, room_repo: RoomRepository) -> None:
        self._game_repo = game_repo
        self._room_repo = room_repo

    async def create_game(self, *, room_id: uuid.UUID, name: str, timezone: str) -> Game:
        game = Game(room_id=room_id, name=name, timezone=timezone)
        return await self._game_repo.add_game(game)

    async def get_game_or_404(self, game_id: uuid.UUID) -> Game:
        game = await self._game_repo.get_game_by_id(game_id)
        if game is None:
            raise GameNotFoundError(f"Partida {game_id} no encontrada")
        return game

    async def list_games_for_room(self, room_id: uuid.UUID) -> list[Game]:
        return await self._game_repo.list_games_for_room(room_id)

    async def create_team(
        self, *, game: Game, name: str, member_1_id: uuid.UUID, member_2_id: uuid.UUID
    ) -> Team:
        if member_1_id == member_2_id:
            raise InvalidTeamMembersError("Los dos miembros del equipo deben ser jugadores distintos")

        for member_id in (member_1_id, member_2_id):
            membership = await self._room_repo.get_membership_by_id(member_id)
            if membership is None or membership.room_id != game.room_id:
                raise InvalidTeamMembersError(
                    f"El jugador {member_id} no pertenece a la sala de esta partida"
                )

        team = Team(game_id=game.id, name=name, member_1_id=member_1_id, member_2_id=member_2_id)
        return await self._game_repo.add_team(team)
