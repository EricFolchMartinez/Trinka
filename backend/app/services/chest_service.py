import uuid
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

from app.models.challenge import RARITY_ORDER
from app.models.challenge_instance import ChallengeInstance
from app.models.chest import ChestInstance, ChestStatus, ChestType
from app.models.game import Game
from app.models.room import RoomMembership
from app.repositories.protocols import ChestRepository, GameRepository
from app.services.challenge_instance_service import ChallengeInstanceService
from app.services.chest_rng import MAX_TAPS, RandomSource, SystemRandomSource, resolve_tap
from app.services.exceptions import (
    ChestAlreadyReservedError,
    ChestAlreadyResolvedError,
    ChestNotFoundError,
    ChestNotReservedError,
    ChestOwnershipError,
    InvalidChestTypeError,
)


@dataclass(frozen=True)
class TapOutcome:
    chest: ChestInstance
    leveled_up: bool
    challenge_instance: ChallengeInstance | None
    pool_low: bool


class ChestService:
    def __init__(
        self,
        chest_repo: ChestRepository,
        game_repo: GameRepository,
        challenge_instance_service: ChallengeInstanceService,
        rng: RandomSource | None = None,
    ) -> None:
        self._chest_repo = chest_repo
        self._game_repo = game_repo
        self._challenge_instance_service = challenge_instance_service
        self._rng = rng or SystemRandomSource()

    async def get_chest_or_404(self, chest_id: uuid.UUID) -> ChestInstance:
        chest = await self._chest_repo.get_chest_by_id(chest_id)
        if chest is None:
            raise ChestNotFoundError(f"Cofre {chest_id} no encontrado")
        return chest

    async def get_or_create_personal_chest(self, game: Game, player: RoomMembership) -> ChestInstance:
        today = self._today_for_game(game)
        existing = await self._chest_repo.get_chest(game.id, ChestType.PERSONAL, today, player.id)
        if existing is not None:
            return existing

        chest = ChestInstance(game_id=game.id, type=ChestType.PERSONAL, player_id=player.id, chest_date=today)
        return await self._chest_repo.add_chest(chest)

    async def get_or_create_bonus_chest(self, game: Game) -> ChestInstance:
        today = self._today_for_game(game)
        existing = await self._chest_repo.get_chest(game.id, ChestType.BONUS, today, None)
        if existing is not None:
            return existing

        chest = ChestInstance(game_id=game.id, type=ChestType.BONUS, player_id=None, chest_date=today)
        return await self._chest_repo.add_chest(chest)

    async def reserve_bonus_chest(self, chest_id: uuid.UUID, player: RoomMembership) -> ChestInstance:
        chest = await self.get_chest_or_404(chest_id)

        if chest.type is not ChestType.BONUS:
            raise InvalidChestTypeError("Solo el cofre bonus admite reserva; el cofre personal ya es tuyo")
        if chest.status is ChestStatus.ABIERTO:
            raise ChestAlreadyResolvedError("Este cofre ya está completamente abierto")
        if chest.status is ChestStatus.RESERVADO:
            if chest.player_id == player.id:
                return chest
            raise ChestAlreadyReservedError("Otro jugador ya está abriendo este cofre")

        chest.player_id = player.id
        chest.status = ChestStatus.RESERVADO
        return await self._chest_repo.add_chest(chest)

    async def tap_chest(self, chest_id: uuid.UUID, player: RoomMembership) -> TapOutcome:
        chest = await self.get_chest_or_404(chest_id)

        if chest.status is ChestStatus.ABIERTO or chest.taps_done >= MAX_TAPS:
            raise ChestAlreadyResolvedError("Este cofre ya está completamente abierto")
        if chest.type is ChestType.BONUS and chest.status is ChestStatus.DISPONIBLE:
            raise ChestNotReservedError("Debes reservar el cofre bonus antes de tocarlo")
        if chest.player_id != player.id:
            raise ChestOwnershipError("Este cofre no es tuyo o todavía no lo has reservado")

        tap_number = chest.taps_done + 1
        leveled_up = resolve_tap(tap_number, self._rng)
        if leveled_up:
            next_index = min(RARITY_ORDER.index(chest.current_level) + 1, len(RARITY_ORDER) - 1)
            chest.current_level = RARITY_ORDER[next_index]
        chest.taps_done = tap_number

        challenge_instance = None
        pool_low = False
        if chest.taps_done >= MAX_TAPS:
            chest.status = ChestStatus.ABIERTO
            game = await self._game_repo.get_game_by_id(chest.game_id)
            challenge_instance, pool_low = await self._challenge_instance_service.create_from_chest(
                chest=chest, room_id=game.room_id
            )

        chest = await self._chest_repo.add_chest(chest)
        return TapOutcome(chest=chest, leveled_up=leveled_up, challenge_instance=challenge_instance, pool_low=pool_low)

    @staticmethod
    def _today_for_game(game: Game) -> date:
        return datetime.now(ZoneInfo(game.timezone)).date()
