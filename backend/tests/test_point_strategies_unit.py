import uuid

from app.models.challenge import MatchFormat, POT_BASE_BY_RARITY, Rarity
from app.services.point_strategies import (
    DosVsDosStrategy,
    DuelResult,
    EquipoStrategy,
    FfaResult,
    STRATEGIES,
    TeamParticipant,
    TodosContraTodosStrategy,
    TwoSideOutcome,
    TwoSideResult,
    UnoVsUnoResult,
    UnoVsUnoStrategy,
    aggregate_team_points,
)

P1, P2, P3, P4 = (uuid.uuid4() for _ in range(4))


def test_strategy_registry_covers_all_formats() -> None:
    assert set(STRATEGIES) == set(MatchFormat)
    assert isinstance(STRATEGIES[MatchFormat.EQUIPO], EquipoStrategy)
    assert isinstance(STRATEGIES[MatchFormat.DOS_VS_DOS], DosVsDosStrategy)
    assert isinstance(STRATEGIES[MatchFormat.UNO_VS_UNO], UnoVsUnoStrategy)
    assert isinstance(STRATEGIES[MatchFormat.TODOS_CONTRA_TODOS], TodosContraTodosStrategy)


class TestEquipoStrategy:
    strategy = EquipoStrategy()
    pot = POT_BASE_BY_RARITY[Rarity.EPICO]  # 20

    def test_side_a_wins(self) -> None:
        result = TwoSideResult(TwoSideOutcome.SIDE_A, (P1, P2), (P3, P4))
        awards = self.strategy.distribute(self.pot, result)
        assert awards == {P1: 10, P2: 10, P3: 2, P4: 2}

    def test_side_b_wins(self) -> None:
        result = TwoSideResult(TwoSideOutcome.SIDE_B, (P1, P2), (P3, P4))
        awards = self.strategy.distribute(self.pot, result)
        assert awards == {P1: 2, P2: 2, P3: 10, P4: 10}

    def test_draw_splits_evenly_between_sides(self) -> None:
        result = TwoSideResult(TwoSideOutcome.DRAW, (P1, P2), (P3, P4))
        awards = self.strategy.distribute(self.pot, result)
        assert awards == {P1: 5, P2: 5, P3: 5, P4: 5}

    def test_winner_always_gets_full_pot_split_between_the_two(self) -> None:
        for rarity, pot in POT_BASE_BY_RARITY.items():
            result = TwoSideResult(TwoSideOutcome.SIDE_A, (P1, P2), (P3, P4))
            awards = self.strategy.distribute(pot, result)
            assert awards[P1] == awards[P2] == round(pot / 2), rarity


class TestDosVsDosStrategy:
    """Misma tabla de puntos que Equipo, aplicada a bandos que no tienen por qué
    coincidir con las parejas oficiales."""

    strategy = DosVsDosStrategy()
    pot = POT_BASE_BY_RARITY[Rarity.EPICO]

    def test_matches_equipo_math(self) -> None:
        equipo_result = TwoSideResult(TwoSideOutcome.SIDE_A, (P1, P2), (P3, P4))
        assert DosVsDosStrategy().distribute(self.pot, equipo_result) == EquipoStrategy().distribute(
            self.pot, equipo_result
        )


class TestUnoVsUnoStrategy:
    strategy = UnoVsUnoStrategy()

    def test_each_duel_splits_half_the_pot_independently(self) -> None:
        pot = POT_BASE_BY_RARITY[Rarity.MITICO]  # 60
        result = UnoVsUnoResult(
            duels=(
                DuelResult(TwoSideOutcome.SIDE_A, P1, P2),
                DuelResult(TwoSideOutcome.DRAW, P3, P4),
            )
        )
        awards = self.strategy.distribute(pot, result)
        assert awards == {P1: 30, P2: 8, P3: 15, P4: 15}

    def test_expected_value_matches_the_other_individual_formats(self) -> None:
        # El pot se reparte a la mitad en cada duelo, precisamente para que el valor
        # esperado total no dependa de qué formato individual salga sorteado.
        pot = POT_BASE_BY_RARITY[Rarity.RARO]  # 10
        result = UnoVsUnoResult(
            duels=(
                DuelResult(TwoSideOutcome.SIDE_A, P1, P2),
                DuelResult(TwoSideOutcome.SIDE_B, P3, P4),
            )
        )
        awards = self.strategy.distribute(pot, result)
        # Cada ganador de duelo recibe lo mismo que "medio pot completo a favor".
        assert awards[P1] == awards[P4] == round(pot / 2 * 1.0)
        assert awards[P2] == awards[P3] == round(pot / 2 * 0.25)


class TestTodosContraTodosStrategy:
    strategy = TodosContraTodosStrategy()

    def test_ranking_awards_decreasing_percentages(self) -> None:
        pot = POT_BASE_BY_RARITY[Rarity.LEGENDARIO]  # 35
        result = FfaResult(ranking=(P1, P2, P3, P4))
        awards = self.strategy.distribute(pot, result)
        assert awards == {P1: 35, P2: 21, P3: 12, P4: 5}

    def test_first_place_always_gets_the_full_pot(self) -> None:
        for pot in POT_BASE_BY_RARITY.values():
            result = FfaResult(ranking=(P1, P2, P3, P4))
            awards = self.strategy.distribute(pot, result)
            assert awards[P1] == pot


def test_aggregate_team_points_sums_members_including_non_participants() -> None:
    team_a, team_b = uuid.uuid4(), uuid.uuid4()
    player_points = {P1: 10, P2: 5}  # P3, P4 no ganaron puntos en este reto concreto
    participants = [
        TeamParticipant(P1, team_a),
        TeamParticipant(P2, team_a),
        TeamParticipant(P3, team_b),
        TeamParticipant(P4, team_b),
    ]

    team_points = aggregate_team_points(player_points, participants)

    assert team_points == {team_a: 15, team_b: 0}


def test_aggregate_team_points_matches_equipo_result_directly() -> None:
    # Para modo Equipo, el marcador de equipo es la suma de los puntos ya redondeados
    # por jugador (no un redondeo aparte a nivel de equipo): el bando ganador siempre
    # da el pot completo (round(x)+round(x)==2*x cuando x es entero), pero el bando
    # perdedor puede diferir en 1 del "pot * 25%" redondeado en bloque por el redondeo
    # independiente de cada mitad (aquí: round(2.5)+round(2.5) = 2+2 = 4, no round(5.0)).
    team_a, team_b = uuid.uuid4(), uuid.uuid4()
    pot = POT_BASE_BY_RARITY[Rarity.EPICO]
    result = TwoSideResult(TwoSideOutcome.SIDE_A, (P1, P2), (P3, P4))
    player_points = EquipoStrategy().distribute(pot, result)
    participants = [
        TeamParticipant(P1, team_a),
        TeamParticipant(P2, team_a),
        TeamParticipant(P3, team_b),
        TeamParticipant(P4, team_b),
    ]

    team_points = aggregate_team_points(player_points, participants)

    assert team_points[team_a] == pot  # 100% del pot para el equipo ganador
    assert team_points[team_b] == 4
