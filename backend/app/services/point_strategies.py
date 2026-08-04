import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from app.models.challenge import MatchFormat

PlayerPoints = dict[uuid.UUID, int]


class TwoSideOutcome(StrEnum):
    SIDE_A = "side_a"
    SIDE_B = "side_b"
    DRAW = "draw"


# % del pot (o de la mitad del pot, en 1 contra 1 doble) según el resultado de un bando.
_WIN_PCT = 1.0
_DRAW_PCT = 0.5
_LOSE_PCT = 0.25


def _two_side_pcts(outcome: TwoSideOutcome) -> tuple[float, float]:
    """Devuelve (pct_lado_a, pct_lado_b) para un resultado de 2 bandos."""
    if outcome is TwoSideOutcome.SIDE_A:
        return _WIN_PCT, _LOSE_PCT
    if outcome is TwoSideOutcome.SIDE_B:
        return _LOSE_PCT, _WIN_PCT
    return _DRAW_PCT, _DRAW_PCT


def _split_side(pot: float, pct: float, players: Iterable[uuid.UUID]) -> PlayerPoints:
    players = list(players)
    per_player = pot * pct / len(players)
    return {player_id: round(per_player) for player_id in players}


@dataclass(frozen=True)
class TwoSideResult:
    """Resultado de un enfrentamiento de 2 bandos: modo Equipo o formato 2 contra 2."""

    outcome: TwoSideOutcome
    side_a_players: tuple[uuid.UUID, ...]
    side_b_players: tuple[uuid.UUID, ...]


@dataclass(frozen=True)
class DuelResult:
    outcome: TwoSideOutcome
    player_a: uuid.UUID
    player_b: uuid.UUID


@dataclass(frozen=True)
class UnoVsUnoResult:
    """Formato '1 contra 1 doble': 2 duelos independientes y simultáneos."""

    duels: tuple[DuelResult, DuelResult]


@dataclass(frozen=True)
class FfaResult:
    """Formato 'todos contra todos': ranking del 1º al 4º puesto."""

    ranking: tuple[uuid.UUID, uuid.UUID, uuid.UUID, uuid.UUID]


class PointDistributionStrategy(Protocol):
    def distribute(self, pot: int, result) -> PlayerPoints: ...


class EquipoStrategy:
    """Gana Equipo A / Gana Equipo B / Empate. Cada bando reparte su % a partes
    iguales entre sus 2 miembros."""

    def distribute(self, pot: int, result: TwoSideResult) -> PlayerPoints:
        pct_a, pct_b = _two_side_pcts(result.outcome)
        return {
            **_split_side(pot, pct_a, result.side_a_players),
            **_split_side(pot, pct_b, result.side_b_players),
        }


class DosVsDosStrategy:
    """2 contra 2 con bandos aleatorios (no necesariamente las parejas oficiales).
    Misma tabla de % que Equipo, aplicada sobre el pot completo."""

    def distribute(self, pot: int, result: TwoSideResult) -> PlayerPoints:
        pct_a, pct_b = _two_side_pcts(result.outcome)
        return {
            **_split_side(pot, pct_a, result.side_a_players),
            **_split_side(pot, pct_b, result.side_b_players),
        }


class UnoVsUnoStrategy:
    """1 contra 1 doble: cada uno de los 2 duelos reparte el pot a la mitad, para que
    el valor esperado total sea equivalente al resto de formatos individuales."""

    def distribute(self, pot: int, result: UnoVsUnoResult) -> PlayerPoints:
        half_pot = pot / 2
        awards: PlayerPoints = {}
        for duel in result.duels:
            pct_a, pct_b = _two_side_pcts(duel.outcome)
            awards[duel.player_a] = round(half_pot * pct_a)
            awards[duel.player_b] = round(half_pot * pct_b)
        return awards


class TodosContraTodosStrategy:
    """Todos contra todos: ranking 1º-4º con % decreciente, cada jugador es su propio bando."""

    _PCT_BY_RANK: tuple[float, float, float, float] = (1.0, 0.60, 0.35, 0.15)

    def distribute(self, pot: int, result: FfaResult) -> PlayerPoints:
        return {
            player_id: round(pot * pct)
            for player_id, pct in zip(result.ranking, self._PCT_BY_RANK, strict=True)
        }


STRATEGIES: dict[MatchFormat, PointDistributionStrategy] = {
    MatchFormat.EQUIPO: EquipoStrategy(),
    MatchFormat.DOS_VS_DOS: DosVsDosStrategy(),
    MatchFormat.UNO_VS_UNO: UnoVsUnoStrategy(),
    MatchFormat.TODOS_CONTRA_TODOS: TodosContraTodosStrategy(),
}


@dataclass(frozen=True)
class TeamParticipant:
    player_id: uuid.UUID
    team_id: uuid.UUID


def aggregate_team_points(
    player_points: PlayerPoints, participants: Iterable[TeamParticipant]
) -> dict[uuid.UUID, int]:
    """Marcador de equipo = suma de los puntos individuales de sus 2 miembros en este
    reto concreto (si uno no participó, aporta 0). Válido para ambos modos: en 'equipo'
    da el mismo resultado que aplicar el % directamente al bando completo."""
    team_points: dict[uuid.UUID, int] = {}
    for participant in participants:
        team_points[participant.team_id] = team_points.get(participant.team_id, 0) + player_points.get(
            participant.player_id, 0
        )
    return team_points
