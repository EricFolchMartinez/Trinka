import pytest
from httpx import AsyncClient

from app.core.config import get_settings


@pytest.fixture
def dev_tools_enabled():
    settings = get_settings()
    original = settings.enable_dev_tools
    settings.enable_dev_tools = True
    yield
    settings.enable_dev_tools = original


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def _seed_and_open_a_chest(client: AsyncClient) -> dict:
    """Siembra un escenario y abre del todo el cofre personal del primer jugador, que es
    lo que hace aparecer un reto jugado."""
    seeded = (await client.post("/dev/seed", json={})).json()
    token = seeded["players"][0]["player_token"]

    chest = (await client.get(f"/games/{seeded['game_id']}/chests/mine", headers=_auth(token))).json()
    last = None
    for _ in range(4):
        last = await client.post(f"/chests/{chest['id']}/tap", headers=_auth(token))
    instance = last.json()["challenge_instance"]

    return {"seeded": seeded, "instance_id": instance["id"], "token": token}


async def test_get_instance_returns_everything_needed_to_render_it(
    client: AsyncClient, dev_tools_enabled
) -> None:
    ctx = await _seed_and_open_a_chest(client)

    response = await client.get(
        f"/challenge-instances/{ctx['instance_id']}", headers=_auth(ctx["token"])
    )

    assert response.status_code == 200
    data = response.json()
    assert data["challenge_title"]
    assert data["challenge_rarity"] in {"comun", "raro", "epico", "legendario", "mitico"}
    assert data["pot"] > 0
    assert data["status"] == "pendiente_resultado"
    assert len(data["participants"]) == 4
    # Los nombres vienen resueltos: la UI no tiene que cruzar listados por su cuenta.
    assert all(p["player_name"] != "Jugador" for p in data["participants"])
    assert all(p["team_name"] != "Equipo" for p in data["participants"])


async def test_get_instance_from_another_room_is_forbidden(
    client: AsyncClient, dev_tools_enabled
) -> None:
    ctx = await _seed_and_open_a_chest(client)
    other = (
        await client.post(
            "/rooms", json={"name": "Otra", "admin_display_name": "X", "admin_pin": "1234"}
        )
    ).json()

    response = await client.get(
        f"/challenge-instances/{ctx['instance_id']}", headers=_auth(other["player_token"])
    )

    assert response.status_code == 403


async def test_list_instances_for_game(client: AsyncClient, dev_tools_enabled) -> None:
    ctx = await _seed_and_open_a_chest(client)
    game_id = ctx["seeded"]["game_id"]

    response = await client.get(
        f"/games/{game_id}/challenge-instances", headers=_auth(ctx["token"])
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == ctx["instance_id"]


async def test_instance_detail_reflects_the_full_resolution_flow(
    client: AsyncClient, dev_tools_enabled
) -> None:
    ctx = await _seed_and_open_a_chest(client)
    players = ctx["seeded"]["players"]
    instance_id = ctx["instance_id"]

    detail = (
        await client.get(f"/challenge-instances/{instance_id}", headers=_auth(ctx["token"]))
    ).json()

    # Propone el jugador 1; confirma alguien que no sea él.
    payload = _result_payload_for(detail)
    proposed = await client.post(
        f"/challenge-instances/{instance_id}/propose-result",
        json=payload,
        headers=_auth(players[0]["player_token"]),
    )
    assert proposed.status_code == 200

    after_propose = (
        await client.get(f"/challenge-instances/{instance_id}", headers=_auth(ctx["token"]))
    ).json()
    assert after_propose["status"] == "pendiente_confirmacion"
    assert after_propose["proposed_by_name"] == players[0]["display_name"]

    confirmer = _pick_confirmer(detail, players)
    confirmed = await client.post(
        f"/challenge-instances/{instance_id}/confirm-result", headers=_auth(confirmer["player_token"])
    )
    assert confirmed.status_code == 200

    after_confirm = (
        await client.get(f"/challenge-instances/{instance_id}", headers=_auth(ctx["token"]))
    ).json()
    assert after_confirm["status"] == "confirmado"
    assert after_confirm["confirmed_by_name"] == confirmer["display_name"]
    assert after_confirm["points_awarded"] is not None


def _result_payload_for(detail: dict) -> dict:
    fmt = detail["resolved_format"]
    if fmt in ("equipo", "2v2"):
        return {"outcome": "side_a"}
    if fmt == "1v1":
        return {"duel_outcomes": ["side_a", "side_b"]}
    return {"ranking": [p["player_id"] for p in detail["participants"]]}


def _pick_confirmer(detail: dict, players: list[dict]) -> dict:
    """En modo equipo debe confirmar alguien del equipo contrario al del proponente."""
    proposer_id = players[0]["membership_id"]
    by_player = {p["player_id"]: p for p in detail["participants"]}
    proposer_team = by_player[proposer_id]["team_id"]

    for player in players[1:]:
        participant = by_player.get(player["membership_id"])
        if participant is not None and participant["team_id"] != proposer_team:
            return player
    return players[1]
