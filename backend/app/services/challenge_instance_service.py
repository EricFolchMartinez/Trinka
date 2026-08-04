import random
import uuid
from dataclasses import dataclass

from app.models.challenge import Challenge, ChallengeMode, MatchFormat, POT_BASE_BY_RARITY
from app.models.challenge_instance import ChallengeInstance, ChallengeInstanceStatus, ChallengeParticipant
from app.models.chest import ChestInstance
from app.models.room import RoomMembership
from app.models.score_ledger import ScoreboardType, ScoreLedger
from app.repositories.protocols import ChallengeInstanceRepository, ChallengeRepository, ChestRepository, GameRepository
from app.schemas.challenge_instance import ProposeResultIn
from app.services.challenge_service import ChallengeService
from app.services.exceptions import (
    ChallengeInstanceNotFoundError,
    GameNotReadyForChallengesError,
    InvalidChallengeInstanceStateError,
    InvalidResultPayloadError,
    UnauthorizedResultActionError,
)
from app.services.point_strategies import (
    STRATEGIES,
    DuelResult,
    FfaResult,
    PlayerPoints,
    TeamParticipant,
    TwoSideOutcome,
    TwoSideResult,
    UnoVsUnoResult,
    aggregate_team_points,
)


def _build_two_side_result(outcome_value: str, participants, side_a_label: str, side_b_label: str) -> TwoSideResult:
    side_a = tuple(p.player_id for p in participants if p.side == side_a_label)
    side_b = tuple(p.player_id for p in participants if p.side == side_b_label)
    return TwoSideResult(TwoSideOutcome(outcome_value), side_a, side_b)


def _build_uno_vs_uno_result(duel_outcomes: list[str], participants) -> UnoVsUnoResult:
    by_side = {p.side: p.player_id for p in participants}
    return UnoVsUnoResult(
        duels=(
            DuelResult(TwoSideOutcome(duel_outcomes[0]), by_side["duel_1_a"], by_side["duel_1_b"]),
            DuelResult(TwoSideOutcome(duel_outcomes[1]), by_side["duel_2_a"], by_side["duel_2_b"]),
        )
    )


@dataclass(frozen=True)
class ParticipantView:
    player_id: uuid.UUID
    player_name: str
    team_id: uuid.UUID
    team_name: str
    side: str | None


@dataclass(frozen=True)
class ChallengeInstanceView:
    """Reto jugado con todo lo que la UI necesita para pintarlo (título del reto, pot en
    juego y nombres de los participantes), resuelto en una sola petición en vez de
    obligar al cliente a cruzar tres listados con la conexión del viaje."""

    instance: ChallengeInstance
    challenge: Challenge
    pot: int
    game_id: uuid.UUID
    participants: list[ParticipantView]
    proposed_by_name: str | None
    confirmed_by_name: str | None


class ChallengeInstanceService:
    def __init__(
        self,
        instance_repo: ChallengeInstanceRepository,
        challenge_repo: ChallengeRepository,
        chest_repo: ChestRepository,
        game_repo: GameRepository,
        challenge_service: ChallengeService,
        room_repo=None,
        rng: random.Random | None = None,
    ) -> None:
        self._instance_repo = instance_repo
        self._challenge_repo = challenge_repo
        self._chest_repo = chest_repo
        self._game_repo = game_repo
        self._challenge_service = challenge_service
        self._room_repo = room_repo
        self._rng = rng or random.SystemRandom()

    async def get_instance_view(self, instance_id: uuid.UUID) -> ChallengeInstanceView:
        instance = await self.get_instance_or_404(instance_id)
        return await self._build_view(instance)

    async def list_instance_views_for_game(self, game_id: uuid.UUID) -> list[ChallengeInstanceView]:
        instances = await self._instance_repo.list_instances_for_game(game_id)
        return [await self._build_view(i) for i in instances]

    async def _build_view(self, instance: ChallengeInstance) -> ChallengeInstanceView:
        challenge = await self._challenge_repo.get_challenge_by_id(instance.challenge_id)
        chest = await self._chest_repo.get_chest_by_id(instance.chest_instance_id)
        game = await self._game_repo.get_game_by_id(chest.game_id)

        team_names = {team.id: team.name for team in game.teams}
        player_names: dict[uuid.UUID, str] = {}
        if self._room_repo is not None:
            for membership in await self._room_repo.list_memberships_for_room(game.room_id):
                player_names[membership.id] = membership.display_name

        participants = [
            ParticipantView(
                player_id=p.player_id,
                player_name=player_names.get(p.player_id, "Jugador"),
                team_id=p.team_id,
                team_name=team_names.get(p.team_id, "Equipo"),
                side=p.side,
            )
            for p in instance.participants
        ]

        return ChallengeInstanceView(
            instance=instance,
            challenge=challenge,
            pot=POT_BASE_BY_RARITY[challenge.rarity],
            game_id=game.id,
            participants=participants,
            proposed_by_name=player_names.get(instance.proposed_by) if instance.proposed_by else None,
            confirmed_by_name=player_names.get(instance.confirmed_by) if instance.confirmed_by else None,
        )

    async def get_instance_or_404(self, instance_id: uuid.UUID) -> ChallengeInstance:
        instance = await self._instance_repo.get_instance_by_id(instance_id)
        if instance is None:
            raise ChallengeInstanceNotFoundError(f"Reto jugado {instance_id} no encontrado")
        return instance

    async def create_from_chest(self, *, chest: ChestInstance, room_id: uuid.UUID) -> tuple[ChallengeInstance, bool]:
        game = await self._game_repo.get_game_by_id(chest.game_id)
        if game is None or len(game.teams) != 2:
            raise GameNotReadyForChallengesError(
                "La partida necesita exactamente 2 equipos definidos antes de poder resolver un cofre"
            )

        challenge, pool_low = await self._challenge_service.pick_challenge_for_rarity(
            room_id=room_id, game_id=chest.game_id, rarity=chest.current_level
        )

        team_a, team_b = game.teams[0], game.teams[1]
        members = [
            (team_a.member_1_id, team_a.id),
            (team_a.member_2_id, team_a.id),
            (team_b.member_1_id, team_b.id),
            (team_b.member_2_id, team_b.id),
        ]

        if challenge.mode is ChallengeMode.EQUIPO:
            resolved_format = MatchFormat.EQUIPO
            ordered_members = members
            sides: list[str | None] = ["side_a", "side_a", "side_b", "side_b"]
        else:
            enabled = [ef.format for ef in challenge.enabled_formats]
            resolved_format = self._rng.choice(enabled)
            ordered_members = list(members)
            self._rng.shuffle(ordered_members)
            if resolved_format is MatchFormat.UNO_VS_UNO:
                sides = ["duel_1_a", "duel_1_b", "duel_2_a", "duel_2_b"]
            elif resolved_format is MatchFormat.DOS_VS_DOS:
                sides = ["side_a", "side_a", "side_b", "side_b"]
            else:
                sides = [None, None, None, None]

        instance = await self._instance_repo.add_instance(
            ChallengeInstance(
                chest_instance_id=chest.id,
                challenge_id=challenge.id,
                resolved_format=resolved_format,
                status=ChallengeInstanceStatus.PENDIENTE_RESULTADO,
            )
        )

        for (player_id, team_id), side in zip(ordered_members, sides, strict=True):
            await self._instance_repo.add_participant(
                ChallengeParticipant(
                    challenge_instance_id=instance.id, player_id=player_id, team_id=team_id, side=side
                )
            )

        return await self.get_instance_or_404(instance.id), pool_low

    async def propose_result(
        self, *, instance_id: uuid.UUID, proposer: RoomMembership, payload: ProposeResultIn
    ) -> ChallengeInstance:
        instance = await self.get_instance_or_404(instance_id)
        if instance.status is not ChallengeInstanceStatus.PENDIENTE_RESULTADO:
            raise InvalidChallengeInstanceStateError("Este reto ya tiene un resultado propuesto o confirmado")

        game = await self._game_for_instance(instance)
        if proposer.room_id != game.room_id:
            raise UnauthorizedResultActionError("Solo un jugador de esta sala puede proponer el resultado")

        instance.result = self._build_result_json(instance.resolved_format, payload, instance.participants)
        instance.status = ChallengeInstanceStatus.PENDIENTE_CONFIRMACION
        instance.proposed_by = proposer.id
        await self._instance_repo.add_instance(instance)
        return instance

    async def confirm_result(self, *, instance_id: uuid.UUID, confirmer: RoomMembership) -> ChallengeInstance:
        instance = await self.get_instance_or_404(instance_id)
        if instance.status is not ChallengeInstanceStatus.PENDIENTE_CONFIRMACION:
            raise InvalidChallengeInstanceStateError("Este reto no tiene un resultado pendiente de confirmar")

        game = await self._game_for_instance(instance)
        if confirmer.room_id != game.room_id:
            raise UnauthorizedResultActionError("Solo un jugador de esta sala puede confirmar el resultado")
        if confirmer.id == instance.proposed_by:
            raise UnauthorizedResultActionError("Quien propone el resultado no puede confirmarlo también")

        self._check_confirmer_side(instance, confirmer.id)

        challenge = await self._challenge_repo.get_challenge_by_id(instance.challenge_id)
        pot = POT_BASE_BY_RARITY[challenge.rarity]

        player_points = self._compute_player_points(instance, pot)
        team_participants = [TeamParticipant(p.player_id, p.team_id) for p in instance.participants]
        team_points = aggregate_team_points(player_points, team_participants)

        instance.status = ChallengeInstanceStatus.CONFIRMADO
        instance.confirmed_by = confirmer.id
        instance.points_awarded = {
            "players": {str(k): v for k, v in player_points.items()},
            "teams": {str(k): v for k, v in team_points.items()},
        }
        await self._instance_repo.add_instance(instance)

        for player_id, points in player_points.items():
            await self._instance_repo.add_ledger_entry(
                ScoreLedger(
                    game_id=game.id,
                    challenge_instance_id=instance.id,
                    scoreboard=ScoreboardType.INDIVIDUAL,
                    player_id=player_id,
                    points=points,
                )
            )
        for team_id, points in team_points.items():
            await self._instance_repo.add_ledger_entry(
                ScoreLedger(
                    game_id=game.id,
                    challenge_instance_id=instance.id,
                    scoreboard=ScoreboardType.EQUIPO,
                    team_id=team_id,
                    points=points,
                )
            )

        return instance

    async def _game_for_instance(self, instance: ChallengeInstance):
        chest = await self._chest_repo.get_chest_by_id(instance.chest_instance_id)
        return await self._game_repo.get_game_by_id(chest.game_id)

    def _check_confirmer_side(self, instance: ChallengeInstance, confirmer_id: uuid.UUID) -> None:
        if instance.resolved_format is not MatchFormat.EQUIPO:
            # Los formatos individuales (1v1 doble/2v2/FFA) no tienen un único "lado
            # contrario" bien definido; basta con que no sea la misma persona que propuso.
            return

        participants = instance.participants
        proposer_participant = next((p for p in participants if p.player_id == instance.proposed_by), None)
        if proposer_participant is None:
            if confirmer_id not in {p.player_id for p in participants}:
                raise UnauthorizedResultActionError("Quien confirma debe ser uno de los jugadores de la partida")
            return

        confirmer_participant = next((p for p in participants if p.player_id == confirmer_id), None)
        if confirmer_participant is None or confirmer_participant.team_id == proposer_participant.team_id:
            raise UnauthorizedResultActionError("El resultado debe confirmarlo alguien del equipo contrario")

    def _build_result_json(self, resolved_format: MatchFormat, payload: ProposeResultIn, participants) -> dict:
        if resolved_format in (MatchFormat.EQUIPO, MatchFormat.DOS_VS_DOS):
            if payload.outcome is None:
                raise InvalidResultPayloadError("Falta 'outcome' para este formato")
            self._validate_outcome(payload.outcome)
            return {"format": resolved_format.value, "outcome": payload.outcome}

        if resolved_format is MatchFormat.UNO_VS_UNO:
            if not payload.duel_outcomes or len(payload.duel_outcomes) != 2:
                raise InvalidResultPayloadError("Se requieren exactamente 2 resultados de duelo")
            for outcome in payload.duel_outcomes:
                self._validate_outcome(outcome)
            return {"format": resolved_format.value, "duel_outcomes": list(payload.duel_outcomes)}

        participant_ids = {p.player_id for p in participants}
        if not payload.ranking or len(payload.ranking) != 4 or set(payload.ranking) != participant_ids:
            raise InvalidResultPayloadError(
                "El ranking debe incluir exactamente a los 4 participantes de la partida, sin repetir"
            )
        return {"format": resolved_format.value, "ranking": [str(pid) for pid in payload.ranking]}

    @staticmethod
    def _validate_outcome(outcome: str) -> None:
        try:
            TwoSideOutcome(outcome)
        except ValueError as exc:
            raise InvalidResultPayloadError(f"Resultado inválido: {outcome!r}") from exc

    def _compute_player_points(self, instance: ChallengeInstance, pot: int) -> PlayerPoints:
        resolved_format = instance.resolved_format
        result_json = instance.result
        participants = instance.participants

        if resolved_format in (MatchFormat.EQUIPO, MatchFormat.DOS_VS_DOS):
            result = _build_two_side_result(result_json["outcome"], participants, "side_a", "side_b")
        elif resolved_format is MatchFormat.UNO_VS_UNO:
            result = _build_uno_vs_uno_result(result_json["duel_outcomes"], participants)
        else:
            ranking = tuple(uuid.UUID(pid) for pid in result_json["ranking"])
            result = FfaResult(ranking=ranking)

        strategy = STRATEGIES[resolved_format]
        return strategy.distribute(pot, result)
