import random
import uuid

from app.models.game import Game
from app.models.tiebreak_chest import TiebreakChest, TiebreakChestStatus
from app.repositories.protocols import GameRepository, TiebreakChestRepository
from app.services.chest_rng import MAX_TAPS
from app.services.exceptions import (
    GameNotReadyForChallengesError,
    TiebreakChestAlreadyResolvedError,
    TiebreakChestNotFoundError,
)


class TiebreakService:
    """Cofre de desempate: mismo ritual de 4 toques que un cofre normal (mantiene la
    tensión), pero sin niveles de rareza. El ganador (100%/0%, sin empate posible) se
    decide únicamente al completar el último toque, para que no quede expuesto por la
    API antes de que termine el ritual."""

    def __init__(self, chest_repo: TiebreakChestRepository, game_repo: GameRepository, rng: random.Random | None = None) -> None:
        self._chest_repo = chest_repo
        self._game_repo = game_repo
        self._rng = rng or random.SystemRandom()

    async def get_or_create(self, game: Game) -> TiebreakChest:
        if len(game.teams) != 2:
            raise GameNotReadyForChallengesError(
                "La partida necesita exactamente 2 equipos definidos antes de poder desempatar"
            )

        existing = await self._chest_repo.get_chest_for_game(game.id)
        if existing is not None:
            return existing

        return await self._chest_repo.add_chest(TiebreakChest(game_id=game.id))

    async def get_chest_or_404(self, chest_id: uuid.UUID) -> TiebreakChest:
        chest = await self._chest_repo.get_chest_by_id(chest_id)
        if chest is None:
            raise TiebreakChestNotFoundError(f"Cofre de desempate {chest_id} no encontrado")
        return chest

    async def tap(self, chest_id: uuid.UUID) -> TiebreakChest:
        chest = await self.get_chest_or_404(chest_id)
        if chest.status is TiebreakChestStatus.ABIERTO or chest.taps_done >= MAX_TAPS:
            raise TiebreakChestAlreadyResolvedError("El desempate ya se ha resuelto")

        chest.taps_done += 1
        if chest.taps_done >= MAX_TAPS:
            game = await self._game_repo.get_game_by_id(chest.game_id)
            chest.winner_team_id = self._rng.choice([team.id for team in game.teams])
            chest.status = TiebreakChestStatus.ABIERTO

        return await self._chest_repo.add_chest(chest)
