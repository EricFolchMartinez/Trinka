from httpx import AsyncClient


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def _setup_game_with_teams(client: AsyncClient) -> dict:
    room = (
        await client.post("/rooms", json={"name": "Viaje", "admin_display_name": "P1", "admin_pin": "1234"})
    ).json()
    invite_code = room["room"]["invite_code"]
    admin_token = room["admin_token"]
    room_id = room["room"]["id"]

    p2 = (await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P2"})).json()
    p3 = (await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P3"})).json()
    p4 = (await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P4"})).json()

    game = (
        await client.post(
            f"/rooms/{room_id}/games", json={"name": "Agosto 2026"}, headers=_auth(admin_token)
        )
    ).json()
    game_id = game["id"]

    await client.post(
        f"/games/{game_id}/teams",
        json={"name": "A", "member_1_id": room["membership"]["id"], "member_2_id": p2["membership"]["id"]},
        headers=_auth(admin_token),
    )
    await client.post(
        f"/games/{game_id}/teams",
        json={"name": "B", "member_1_id": p3["membership"]["id"], "member_2_id": p4["membership"]["id"]},
        headers=_auth(admin_token),
    )

    for rarity in ("comun", "raro", "epico", "legendario", "mitico"):
        await client.post(
            f"/rooms/{room_id}/challenges",
            json={"title": f"Reto {rarity}", "rarity": rarity, "mode": "equipo", "enabled_formats": []},
            headers=_auth(admin_token),
        )

    return {
        "room_id": room_id,
        "admin_token": admin_token,
        "game_id": game_id,
        "players": [room, p2, p3, p4],
    }


async def test_personal_chest_is_created_lazily_and_is_idempotent(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    p1_token = ctx["players"][0]["player_token"]

    first = await client.get(f"/games/{ctx['game_id']}/chests/mine", headers=_auth(p1_token))
    assert first.status_code == 200
    assert first.json()["status"] == "disponible"
    assert first.json()["taps_done"] == 0

    second = await client.get(f"/games/{ctx['game_id']}/chests/mine", headers=_auth(p1_token))
    assert second.json()["id"] == first.json()["id"]


async def test_bonus_chest_reservation_is_exclusive(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    p1_token = ctx["players"][0]["player_token"]
    p2_token = ctx["players"][1]["player_token"]

    bonus = (await client.get(f"/games/{ctx['game_id']}/chests/bonus", headers=_auth(p1_token))).json()
    assert bonus["player_id"] is None

    reserved = await client.post(f"/chests/{bonus['id']}/reserve", headers=_auth(p1_token))
    assert reserved.status_code == 200
    assert reserved.json()["status"] == "reservado"

    idempotent = await client.post(f"/chests/{bonus['id']}/reserve", headers=_auth(p1_token))
    assert idempotent.status_code == 200

    blocked = await client.post(f"/chests/{bonus['id']}/reserve", headers=_auth(p2_token))
    assert blocked.status_code == 409


async def test_tap_bonus_chest_before_reserving_is_rejected(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    p1_token = ctx["players"][0]["player_token"]

    bonus = (await client.get(f"/games/{ctx['game_id']}/chests/bonus", headers=_auth(p1_token))).json()
    response = await client.post(f"/chests/{bonus['id']}/tap", headers=_auth(p1_token))
    assert response.status_code == 409


async def test_tap_chest_owned_by_someone_else_is_forbidden(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    p1_token = ctx["players"][0]["player_token"]
    p2_token = ctx["players"][1]["player_token"]

    chest = (await client.get(f"/games/{ctx['game_id']}/chests/mine", headers=_auth(p1_token))).json()
    response = await client.post(f"/chests/{chest['id']}/tap", headers=_auth(p2_token))
    assert response.status_code == 403


async def test_four_taps_open_the_chest_and_spawn_a_challenge_instance(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    p1_token = ctx["players"][0]["player_token"]

    chest = (await client.get(f"/games/{ctx['game_id']}/chests/mine", headers=_auth(p1_token))).json()

    last_response = None
    for _ in range(4):
        last_response = await client.post(f"/chests/{chest['id']}/tap", headers=_auth(p1_token))
        assert last_response.status_code == 200

    data = last_response.json()
    assert data["chest"]["status"] == "abierto"
    assert data["chest"]["taps_done"] == 4
    assert data["challenge_instance"] is not None
    assert len(data["challenge_instance"]["participants"]) == 4

    again = await client.post(f"/chests/{chest['id']}/tap", headers=_auth(p1_token))
    assert again.status_code == 409


async def test_get_chest_for_a_game_outside_your_room_is_forbidden(client: AsyncClient) -> None:
    ctx_a = await _setup_game_with_teams(client)
    room_b = (
        await client.post("/rooms", json={"name": "Otra sala", "admin_display_name": "X", "admin_pin": "1234"})
    ).json()

    response = await client.get(
        f"/games/{ctx_a['game_id']}/chests/mine", headers=_auth(room_b["player_token"])
    )
    assert response.status_code == 403
