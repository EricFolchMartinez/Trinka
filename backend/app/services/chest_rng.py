import random
from collections.abc import Sequence
from typing import Protocol

# Probabilidad de subir de nivel en cada toque (índice 0 = toque 1). Se recibe como
# parámetro en resolve_tap en vez de quedar hardcodeada dentro de la lógica de negocio,
# para poder testear con probabilidades fijas y detectar sesgos.
DEFAULT_TAP_PROBABILITIES: tuple[float, float, float, float] = (0.50, 0.35, 0.20, 0.10)

MAX_TAPS = len(DEFAULT_TAP_PROBABILITIES)


class RandomSource(Protocol):
    def random(self) -> float:
        """Devuelve un float en [0, 1)."""
        ...


class SystemRandomSource:
    """Fuente de aleatoriedad por defecto para producción (no determinista)."""

    def __init__(self) -> None:
        self._rng = random.SystemRandom()

    def random(self) -> float:
        return self._rng.random()


def resolve_tap(tap_number: int, rng: RandomSource, probabilities: Sequence[float] = DEFAULT_TAP_PROBABILITIES) -> bool:
    """Resuelve el toque nº `tap_number` (1-indexado) y devuelve True si sube de nivel.

    El resultado se genera aquí, en el servidor: el cliente solo indica qué número de
    toque está registrando, nunca envía el resultado.
    """
    if not 1 <= tap_number <= len(probabilities):
        raise ValueError(f"tap_number debe estar entre 1 y {len(probabilities)}, recibido {tap_number}")

    return rng.random() < probabilities[tap_number - 1]
