import random
import uuid

from app.models.challenge import Challenge, ChallengeEnabledFormat, ChallengeMode, INDIVIDUAL_FORMATS, MatchFormat, Rarity
from app.repositories.protocols import ChallengeRepository
from app.services.exceptions import ChallengeNotFoundError, EmptyChallengePoolError, InvalidChallengeFormatsError


def _validate_formats(mode: ChallengeMode, enabled_formats: list[MatchFormat]) -> None:
    if mode is ChallengeMode.EQUIPO:
        if enabled_formats:
            raise InvalidChallengeFormatsError("Un reto de modo 'equipo' no admite formatos habilitados")
        return

    if not enabled_formats:
        raise InvalidChallengeFormatsError("Un reto individual debe habilitar al menos un formato")
    if len(set(enabled_formats)) != len(enabled_formats):
        raise InvalidChallengeFormatsError("No se puede habilitar el mismo formato más de una vez")
    invalid = [f for f in enabled_formats if f not in INDIVIDUAL_FORMATS]
    if invalid:
        raise InvalidChallengeFormatsError(f"Formato(s) no válidos para un reto individual: {invalid}")


class ChallengeService:
    def __init__(self, challenge_repo: ChallengeRepository, rng: random.Random | None = None) -> None:
        self._challenge_repo = challenge_repo
        self._rng = rng or random.SystemRandom()

    async def create_challenge(
        self,
        *,
        room_id: uuid.UUID,
        title: str,
        description: str | None,
        rarity: Rarity,
        mode: ChallengeMode,
        enabled_formats: list[MatchFormat],
    ) -> Challenge:
        _validate_formats(mode, enabled_formats)

        challenge = Challenge(room_id=room_id, title=title, description=description, rarity=rarity, mode=mode)
        challenge = await self._challenge_repo.add_challenge(challenge)

        for fmt in enabled_formats:
            await self._challenge_repo.add_enabled_format(
                ChallengeEnabledFormat(challenge_id=challenge.id, format=fmt)
            )

        return await self.get_challenge_or_404(challenge.id)

    async def save(self, challenge: Challenge) -> Challenge:
        return await self._challenge_repo.add_challenge(challenge)

    async def get_challenge_or_404(self, challenge_id: uuid.UUID) -> Challenge:
        challenge = await self._challenge_repo.get_challenge_by_id(challenge_id)
        if challenge is None:
            raise ChallengeNotFoundError(f"Reto {challenge_id} no encontrado")
        return challenge

    async def list_challenges_for_room(self, room_id: uuid.UUID) -> list[Challenge]:
        return await self._challenge_repo.list_challenges_for_room(room_id)

    async def pick_challenge_for_rarity(
        self, *, room_id: uuid.UUID, game_id: uuid.UUID, rarity: Rarity
    ) -> tuple[Challenge, bool]:
        """Elige un reto activo de esa rareza no jugado aún en esta partida. Si el pool
        está agotado, recicla entre todos los retos activos de esa rareza y devuelve
        pool_low=True para que el admin pueda ampliar el catálogo."""
        candidates = await self._challenge_repo.list_active_challenges_by_rarity(room_id, rarity)
        if not candidates:
            raise EmptyChallengePoolError(
                f"No hay retos activos de rareza {rarity} en esta sala: el admin debe crear alguno"
            )

        played_ids = await self._challenge_repo.get_played_challenge_ids_for_game(game_id)
        unplayed = [c for c in candidates if c.id not in played_ids]

        if unplayed:
            return self._rng.choice(unplayed), False

        return self._rng.choice(candidates), True
