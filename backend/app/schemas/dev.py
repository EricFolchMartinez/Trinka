import uuid

from pydantic import BaseModel, Field


class SeedScenarioIn(BaseModel):
    room_name: str = Field(default="Sala de pruebas", min_length=1, max_length=120)
    game_name: str = Field(default="Partida de pruebas", min_length=1, max_length=120)


class DevPlayerOut(BaseModel):
    """Incluye el token de jugador ya emitido para poder entrar como esa persona con un
    toque. Por eso estos endpoints solo existen con ENABLE_DEV_TOOLS activado."""

    membership_id: uuid.UUID
    display_name: str
    is_admin: bool
    player_token: str
    admin_token: str | None = None


class DevScenarioOut(BaseModel):
    room_id: uuid.UUID
    room_name: str
    invite_code: str
    admin_pin: str
    game_id: uuid.UUID
    game_name: str
    players: list[DevPlayerOut]
