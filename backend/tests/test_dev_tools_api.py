import pytest
from httpx import AsyncClient

from app.core.config import get_settings


@pytest.fixture
def dev_tools_enabled():
    """Activa las herramientas de desarrollo solo durante el test. `get_settings` está
    cacheado con lru_cache, así que se muta la instancia ya construida y se restaura."""
    settings = get_settings()
    original = settings.enable_dev_tools
    settings.enable_dev_tools = True
    yield
    settings.enable_dev_tools = original


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def test_dev_endpoints_are_closed_by_default(client: AsyncClient) -> None:
    """El flag es false por defecto: un despliegue que se olvide de configurarlo no debe
    acabar repartiendo tokens de autenticación."""
    assert get_settings().enable_dev_tools is False

    response = await client.post("/dev/seed", json={})

    assert response.status_code == 404


async def test_seed_creates_a_fully_playable_scenario(client: AsyncClient, dev_tools_enabled) -> None:
    response = await client.post("/dev/seed", json={})

    assert response.status_code == 201
    data = response.json()

    assert data["invite_code"]
    assert data["admin_pin"] == "1234"
    assert len(data["players"]) == 4

    admins = [p for p in data["players"] if p["is_admin"]]
    assert len(admins) == 1
    assert admins[0]["admin_token"] is not None
    assert all(p["player_token"] for p in data["players"])
    assert all(p["admin_token"] is None for p in data["players"] if not p["is_admin"])


async def test_seeded_game_already_has_the_two_teams(client: AsyncClient, dev_tools_enabled) -> None:
    seeded = (await client.post("/dev/seed", json={})).json()
    player_token = seeded["players"][0]["player_token"]

    game = await client.get(f"/games/{seeded['game_id']}", headers=_auth(player_token))

    assert game.status_code == 200
    detail = game.json()
    assert len(detail["teams"]) == 2
    assert len(detail["individual_scoreboard"]) == 4
    assert all(entry["points"] == 0 for entry in detail["individual_scoreboard"])


async def test_seeded_catalog_covers_every_rarity(client: AsyncClient, dev_tools_enabled) -> None:
    """Si faltara una rareza, abrir un cofre fallaría justo cuando saliera esa rareza."""
    seeded = (await client.post("/dev/seed", json={})).json()
    player_token = seeded["players"][0]["player_token"]

    challenges = await client.get(f"/rooms/{seeded['room_id']}/challenges", headers=_auth(player_token))

    assert challenges.status_code == 200
    rarities = {c["rarity"] for c in challenges.json()}
    assert rarities == {"comun", "raro", "epico", "legendario", "mitico"}


async def test_seeded_tokens_actually_work(client: AsyncClient, dev_tools_enabled) -> None:
    seeded = (await client.post("/dev/seed", json={})).json()

    for player in seeded["players"]:
        mine = await client.get("/rooms/mine", headers=_auth(player["player_token"]))
        assert mine.status_code == 200
        assert mine.json()["my_membership"]["display_name"] == player["display_name"]


async def test_seed_accepts_custom_names(client: AsyncClient, dev_tools_enabled) -> None:
    response = await client.post(
        "/dev/seed", json={"room_name": "Mi sala", "game_name": "Mi partida"}
    )

    data = response.json()
    assert data["room_name"] == "Mi sala"
    assert data["game_name"] == "Mi partida"


async def test_each_seed_creates_an_independent_scenario(client: AsyncClient, dev_tools_enabled) -> None:
    first = (await client.post("/dev/seed", json={})).json()
    second = (await client.post("/dev/seed", json={})).json()

    assert first["room_id"] != second["room_id"]
    assert first["invite_code"] != second["invite_code"]
