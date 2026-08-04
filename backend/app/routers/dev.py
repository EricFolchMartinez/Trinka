import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import get_settings
from app.core.deps import ChallengeServiceDep, GameServiceDep, RoomServiceDep
from app.core.security import create_admin_token, create_player_token
from app.schemas.dev import DevPlayerOut, DevScenarioOut, SeedScenarioIn
from app.services.dev_seed_service import DevSeedService, SeededScenario

logger = logging.getLogger("tripchest.dev")


def require_dev_tools_enabled() -> None:
    """Cierra el acceso a todo este router salvo que se active explícitamente.

    Estos endpoints devuelven tokens de autenticación ya emitidos, así que en producción
    serían un agujero de seguridad. El flag es `false` por defecto justo para que no
    baste con olvidarse de configurar el entorno.
    """
    if not get_settings().enable_dev_tools:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not Found")


router = APIRouter(prefix="/dev", tags=["dev"], dependencies=[Depends(require_dev_tools_enabled)])


@router.post("/seed", response_model=DevScenarioOut, status_code=201)
async def seed_scenario(
    payload: SeedScenarioIn,
    room_service: RoomServiceDep,
    game_service: GameServiceDep,
    challenge_service: ChallengeServiceDep,
) -> DevScenarioOut:
    """Crea un escenario jugable completo: sala, 4 jugadores, partida, las dos parejas y
    un catálogo de retos que cubre todas las rarezas."""
    service = DevSeedService(room_service, game_service, challenge_service)
    scenario = await service.create_scenario(room_name=payload.room_name, game_name=payload.game_name)
    logger.info("dev_scenario_seeded", extra={"room_id": str(scenario.room.id)})
    return _to_out(scenario)


def _to_out(scenario: SeededScenario) -> DevScenarioOut:
    room_id = str(scenario.room.id)
    return DevScenarioOut(
        room_id=scenario.room.id,
        room_name=scenario.room.name,
        invite_code=scenario.room.invite_code,
        admin_pin=scenario.admin_pin,
        game_id=scenario.game.id,
        game_name=scenario.game.name,
        players=[
            DevPlayerOut(
                membership_id=player.membership.id,
                display_name=player.membership.display_name,
                is_admin=player.is_admin,
                player_token=create_player_token(str(player.membership.id), room_id),
                admin_token=create_admin_token(room_id) if player.is_admin else None,
            )
            for player in scenario.players
        ],
    )
