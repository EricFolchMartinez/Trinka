import pytest

from app.services.chest_rng import DEFAULT_TAP_PROBABILITIES, MAX_TAPS, resolve_tap


class FixedRandomSource:
    """Fuente de aleatoriedad determinista para tests: siempre devuelve el mismo valor."""

    def __init__(self, value: float) -> None:
        self.value = value

    def random(self) -> float:
        return self.value


class SequenceRandomSource:
    """Devuelve valores predefinidos en orden, uno por llamada."""

    def __init__(self, values: list[float]) -> None:
        self._values = iter(values)

    def random(self) -> float:
        return next(self._values)


def test_default_probabilities_match_spec() -> None:
    assert DEFAULT_TAP_PROBABILITIES == (0.50, 0.35, 0.20, 0.10)
    assert MAX_TAPS == 4


@pytest.mark.parametrize(
    "tap_number,probability",
    [(1, 0.50), (2, 0.35), (3, 0.20), (4, 0.10)],
)
def test_tap_succeeds_when_roll_is_below_probability(tap_number: int, probability: float) -> None:
    rng = FixedRandomSource(probability - 0.0001)
    assert resolve_tap(tap_number, rng) is True


@pytest.mark.parametrize(
    "tap_number,probability",
    [(1, 0.50), (2, 0.35), (3, 0.20), (4, 0.10)],
)
def test_tap_fails_when_roll_is_at_or_above_probability(tap_number: int, probability: float) -> None:
    rng = FixedRandomSource(probability)
    assert resolve_tap(tap_number, rng) is False

    rng_above = FixedRandomSource(probability + 0.01)
    assert resolve_tap(tap_number, rng_above) is False


def test_roll_of_zero_always_succeeds() -> None:
    rng = FixedRandomSource(0.0)
    for tap_number in range(1, MAX_TAPS + 1):
        assert resolve_tap(tap_number, rng) is True


def test_roll_just_under_one_always_fails() -> None:
    rng = FixedRandomSource(0.999999)
    for tap_number in range(1, MAX_TAPS + 1):
        assert resolve_tap(tap_number, rng) is False


@pytest.mark.parametrize("invalid_tap", [0, -1, 5, 100])
def test_invalid_tap_number_raises(invalid_tap: int) -> None:
    with pytest.raises(ValueError):
        resolve_tap(invalid_tap, FixedRandomSource(0.0))


def test_custom_probabilities_are_respected_not_hardcoded() -> None:
    custom_probabilities = (1.0, 1.0, 1.0, 1.0)  # siempre sube
    rng = FixedRandomSource(0.999)
    for tap_number in range(1, 5):
        assert resolve_tap(tap_number, rng, custom_probabilities) is True

    zero_probabilities = (0.0, 0.0, 0.0, 0.0)  # nunca sube
    rng2 = FixedRandomSource(0.0)
    for tap_number in range(1, 5):
        assert resolve_tap(tap_number, rng2, zero_probabilities) is False


def test_full_sequence_of_four_taps_never_downgrades() -> None:
    # Sube en el toque 1, falla en el 2, sube en el 3, sube en el 4: nivel solo puede
    # subir o mantenerse, nunca bajar, sea cual sea la secuencia de resultados.
    rng = SequenceRandomSource([0.1, 0.9, 0.1, 0.05])
    outcomes = [resolve_tap(tap, rng) for tap in range(1, 5)]
    assert outcomes == [True, False, True, True]

    level = 0
    for leveled_up in outcomes:
        if leveled_up:
            level += 1
    assert level == 3  # subió en 3 de los 4 toques, nunca bajó
    assert level <= MAX_TAPS
