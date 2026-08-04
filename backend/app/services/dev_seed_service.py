from dataclasses import dataclass

from app.models.challenge import ChallengeMode, MatchFormat, Rarity
from app.models.game import Game
from app.models.room import Room, RoomMembership
from app.services.challenge_service import ChallengeService
from app.services.game_service import GameService
from app.services.room_service import RoomService

# Catálogo de retos de ejemplo. Cubre TODAS las rarezas a propósito: el cofre sortea una
# rareza y luego busca un reto de esa rareza, así que dejar una sin cubrir haría fallar
# la apertura del cofre justo cuando toca la rareza que falta.
_SEED_CHALLENGES: list[tuple[str, str, Rarity, ChallengeMode, list[MatchFormat]]] = [
    (
        "Piedra, papel o tijera",
        "Al mejor de tres. Sin trampas.",
        Rarity.COMUN,
        ChallengeMode.INDIVIDUAL,
        [MatchFormat.UNO_VS_UNO],
    ),
    (
        "Aguantar la respiración",
        "Quien aguante más tiempo sin respirar.",
        Rarity.COMUN,
        ChallengeMode.INDIVIDUAL,
        [MatchFormat.TODOS_CONTRA_TODOS],
    ),
    (
        "Guerra de pulgares",
        "Torneo rápido entre las dos parejas.",
        Rarity.COMUN,
        ChallengeMode.EQUIPO,
        [],
    ),
    (
        "Adivina la canción",
        "Se tararea una canción y el rival tiene que acertarla en 30 segundos.",
        Rarity.RARO,
        ChallengeMode.INDIVIDUAL,
        [MatchFormat.UNO_VS_UNO, MatchFormat.DOS_VS_DOS],
    ),
    (
        "Carrera hasta la orilla",
        "Desde la toalla hasta el agua y vuelta.",
        Rarity.RARO,
        ChallengeMode.INDIVIDUAL,
        [MatchFormat.TODOS_CONTRA_TODOS],
    ),
    (
        "Construir el castillo de arena más alto",
        "Diez minutos. Gana el más alto que aguante en pie.",
        Rarity.EPICO,
        ChallengeMode.EQUIPO,
        [],
    ),
    (
        "Quiz del viaje",
        "Preguntas sobre el sitio donde estáis. Quien más acierte.",
        Rarity.EPICO,
        ChallengeMode.INDIVIDUAL,
        [MatchFormat.TODOS_CONTRA_TODOS, MatchFormat.DOS_VS_DOS],
    ),
    (
        "Reto de baile",
        "Cada uno se inventa una coreografía de 20 segundos. Vota el bando contrario.",
        Rarity.LEGENDARIO,
        ChallengeMode.INDIVIDUAL,
        [MatchFormat.UNO_VS_UNO, MatchFormat.DOS_VS_DOS, MatchFormat.TODOS_CONTRA_TODOS],
    ),
    (
        "El gran duelo de la cena",
        "Cada pareja cocina algo. El resto puntúa a ciegas.",
        Rarity.LEGENDARIO,
        ChallengeMode.EQUIPO,
        [],
    ),
    (
        "La prueba mítica",
        "Una prueba final decidida entre todos, a vida o muerte.",
        Rarity.MITICO,
        ChallengeMode.EQUIPO,
        [],
    ),
    (
        "Rey del karaoke",
        "Cada uno canta una canción. Gana quien menos vergüenza dé.",
        Rarity.MITICO,
        ChallengeMode.INDIVIDUAL,
        [MatchFormat.TODOS_CONTRA_TODOS],
    ),
]

_SEED_PLAYER_NAMES = ["Eric", "Marta", "Joan", "Laia"]
_SEED_ADMIN_PIN = "1234"


@dataclass(frozen=True)
class SeededPlayer:
    membership: RoomMembership
    is_admin: bool


@dataclass(frozen=True)
class SeededScenario:
    room: Room
    game: Game
    players: list[SeededPlayer]
    admin_pin: str


class DevSeedService:
    """Crea de una sentada un escenario jugable completo: sala, 4 jugadores, partida,
    las 2 parejas y un catálogo de retos que cubre todas las rarezas.

    Existe solo para poder probar la app sin tener que registrar 4 jugadores a mano cada
    vez. Nunca debe estar accesible en producción (ver `Settings.enable_dev_tools`).
    """

    def __init__(
        self,
        room_service: RoomService,
        game_service: GameService,
        challenge_service: ChallengeService,
    ) -> None:
        self._room_service = room_service
        self._game_service = game_service
        self._challenge_service = challenge_service

    async def create_scenario(self, *, room_name: str, game_name: str) -> SeededScenario:
        room, admin_membership = await self._room_service.create_room(
            name=room_name,
            admin_display_name=_SEED_PLAYER_NAMES[0],
            admin_pin=_SEED_ADMIN_PIN,
        )
        players = [SeededPlayer(membership=admin_membership, is_admin=True)]

        for name in _SEED_PLAYER_NAMES[1:]:
            _, membership = await self._room_service.join_room(
                invite_code=room.invite_code, display_name=name
            )
            players.append(SeededPlayer(membership=membership, is_admin=False))

        game = await self._game_service.create_game(
            room_id=room.id, name=game_name, timezone="Europe/Madrid"
        )
        await self._game_service.create_team(
            game=game,
            name="Los Corales",
            member_1_id=players[0].membership.id,
            member_2_id=players[1].membership.id,
        )
        await self._game_service.create_team(
            game=game,
            name="Las Gaviotas",
            member_1_id=players[2].membership.id,
            member_2_id=players[3].membership.id,
        )

        for title, description, rarity, mode, formats in _SEED_CHALLENGES:
            await self._challenge_service.create_challenge(
                room_id=room.id,
                title=title,
                description=description,
                rarity=rarity,
                mode=mode,
                enabled_formats=formats,
            )

        return SeededScenario(room=room, game=game, players=players, admin_pin=_SEED_ADMIN_PIN)
