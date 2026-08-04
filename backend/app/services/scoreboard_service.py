from app.models.game import Game
from app.repositories.protocols import ChallengeInstanceRepository, RoomRepository
from app.schemas.scoreboard import ScoreboardEntry


class ScoreboardService:
    """Los marcadores nunca se leen de un campo mutable: siempre se recalculan como
    SUM(puntos) sobre el ScoreLedger, y se rellenan a 0 los jugadores/equipos que
    todavía no han puntuado, para que el marcador muestre a todo el mundo desde el
    primer momento."""

    def __init__(self, instance_repo: ChallengeInstanceRepository, room_repo: RoomRepository) -> None:
        self._instance_repo = instance_repo
        self._room_repo = room_repo

    async def get_individual_scoreboard(self, game: Game) -> list[ScoreboardEntry]:
        memberships = await self._room_repo.list_memberships_for_room(game.room_id)
        totals = await self._instance_repo.sum_points_by_player(game.id)

        entries = [
            ScoreboardEntry(id=m.id, name=m.display_name, points=totals.get(m.id, 0)) for m in memberships
        ]
        entries.sort(key=lambda e: e.points, reverse=True)
        return entries

    async def get_team_scoreboard(self, game: Game) -> list[ScoreboardEntry]:
        totals = await self._instance_repo.sum_points_by_team(game.id)

        entries = [ScoreboardEntry(id=t.id, name=t.name, points=totals.get(t.id, 0)) for t in game.teams]
        entries.sort(key=lambda e: e.points, reverse=True)
        return entries

    @staticmethod
    def teams_are_tied(team_scoreboard: list[ScoreboardEntry]) -> bool:
        if len(team_scoreboard) != 2:
            return False
        return team_scoreboard[0].points == team_scoreboard[1].points
