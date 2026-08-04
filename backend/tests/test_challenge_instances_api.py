from httpx import AsyncClient


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def _setup_opened_chest_instance(client: AsyncClient) -> dict:
    room = (
        await client.post("/rooms", json={"name": "Viaje", "admin_display_name": "P1", "admin_pin": "1234"})
    ).json()
    invite_code = room["room"]["invite_code"]
    admin_token = room["admin_token"]
    room_id = room["room"]["id"]

    p2 = (await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P2"})).json()
    p3 = (await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P3"})).json()
    p4 = (await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P4"})).json()
    players = [room, p2, p3, p4]

    game = (
        await client.post(f"/rooms/{room_id}/games", json={"name": "Agosto 2026"}, headers=_auth(admin_token))
    ).json()
    game_id = game["id"]

    team_a = (
        await client.post(
            f"/games/{game_id}/teams",
            json={"name": "A", "member_1_id": room["membership"]["id"], "member_2_id": p2["membership"]["id"]},
            headers=_auth(admin_token),
        )
    ).json()
    team_b = (
        await client.post(
            f"/games/{game_id}/teams",
            json={"name": "B", "member_1_id": p3["membership"]["id"], "member_2_id": p4["membership"]["id"]},
            headers=_auth(admin_token),
        )
    ).json()

    for rarity in ("comun", "raro", "epico", "legendario", "mitico"):
        await client.post(
            f"/rooms/{room_id}/challenges",
            json={"title": f"Reto {rarity}", "rarity": rarity, "mode": "equipo", "enabled_formats": []},
            headers=_auth(admin_token),
        )

    chest = (await client.get(f"/games/{game_id}/chests/mine", headers=_auth(room["player_token"]))).json()
    last = None
    for _ in range(4):
        last = await client.post(f"/chests/{chest['id']}/tap", headers=_auth(room["player_token"]))
    instance = last.json()["challenge_instance"]

    return {"instance": instance, "players": players, "team_a": team_a, "team_b": team_b}


async def test_propose_then_confirm_by_opposing_team_applies_points(client: AsyncClient) -> None:
    ctx = await _setup_opened_chest_instance(client)
    instance_id = ctx["instance"]["id"]
    p1, p2, p3, p4 = ctx["players"]

    propose = await client.post(
        f"/challenge-instances/{instance_id}/propose-result",
        json={"outcome": "side_a"},
        headers=_auth(p1["player_token"]),
    )
    assert propose.status_code == 200
    assert propose.json()["status"] == "pendiente_confirmacion"

    same_team_confirm = await client.post(
        f"/challenge-instances/{instance_id}/confirm-result", headers=_auth(p2["player_token"])
    )
    assert same_team_confirm.status_code == 403

    confirm = await client.post(
        f"/challenge-instances/{instance_id}/confirm-result", headers=_auth(p3["player_token"])
    )
    assert confirm.status_code == 200
    data = confirm.json()
    assert data["status"] == "confirmado"
    assert data["points_awarded"]["teams"][ctx["team_a"]["id"]] > data["points_awarded"]["teams"][ctx["team_b"]["id"]]


async def test_proposer_cannot_confirm_their_own_result(client: AsyncClient) -> None:
    ctx = await _setup_opened_chest_instance(client)
    instance_id = ctx["instance"]["id"]
    p1 = ctx["players"][0]

    await client.post(
        f"/challenge-instances/{instance_id}/propose-result",
        json={"outcome": "side_a"},
        headers=_auth(p1["player_token"]),
    )
    response = await client.post(
        f"/challenge-instances/{instance_id}/confirm-result", headers=_auth(p1["player_token"])
    )
    assert response.status_code == 403


async def test_invalid_outcome_value_is_rejected(client: AsyncClient) -> None:
    ctx = await _setup_opened_chest_instance(client)
    instance_id = ctx["instance"]["id"]
    p1 = ctx["players"][0]

    response = await client.post(
        f"/challenge-instances/{instance_id}/propose-result",
        json={"outcome": "not_a_real_outcome"},
        headers=_auth(p1["player_token"]),
    )
    assert response.status_code == 422


async def test_confirm_without_a_prior_proposal_is_rejected(client: AsyncClient) -> None:
    ctx = await _setup_opened_chest_instance(client)
    instance_id = ctx["instance"]["id"]
    p2 = ctx["players"][1]

    response = await client.post(
        f"/challenge-instances/{instance_id}/confirm-result", headers=_auth(p2["player_token"])
    )
    assert response.status_code == 409
