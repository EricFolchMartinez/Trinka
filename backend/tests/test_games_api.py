from httpx import AsyncClient


async def _create_room(client: AsyncClient, name: str = "Viaje Costa Brava") -> dict:
    response = await client.post(
        "/rooms",
        json={"name": name, "admin_display_name": "Eric", "admin_pin": "1234"},
    )
    assert response.status_code == 201
    return response.json()


async def _join(client: AsyncClient, invite_code: str, display_name: str) -> dict:
    response = await client.post(f"/rooms/{invite_code}/join", json={"display_name": display_name})
    assert response.status_code == 201
    return response.json()


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def test_create_game_requires_admin_token(client: AsyncClient) -> None:
    room_data = await _create_room(client)
    room_id = room_data["room"]["id"]
    player_token = room_data["player_token"]
    admin_token = room_data["admin_token"]

    no_auth = await client.post(f"/rooms/{room_id}/games", json={"name": "Agosto 2026"})
    assert no_auth.status_code == 401

    wrong_scope = await client.post(
        f"/rooms/{room_id}/games", json={"name": "Agosto 2026"}, headers=_auth(player_token)
    )
    assert wrong_scope.status_code == 403

    ok = await client.post(
        f"/rooms/{room_id}/games", json={"name": "Agosto 2026"}, headers=_auth(admin_token)
    )
    assert ok.status_code == 201
    assert ok.json()["name"] == "Agosto 2026"


async def test_create_game_with_admin_token_from_other_room_fails(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")

    response = await client.post(
        f"/rooms/{room_b['room']['id']}/games",
        json={"name": "Agosto 2026"},
        headers=_auth(room_a["admin_token"]),
    )

    assert response.status_code == 403


async def test_get_game_requires_membership_of_its_room(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")

    game = await client.post(
        f"/rooms/{room_a['room']['id']}/games",
        json={"name": "Agosto 2026"},
        headers=_auth(room_a["admin_token"]),
    )
    game_id = game.json()["id"]

    ok = await client.get(f"/games/{game_id}", headers=_auth(room_a["player_token"]))
    assert ok.status_code == 200

    forbidden = await client.get(f"/games/{game_id}", headers=_auth(room_b["player_token"]))
    assert forbidden.status_code == 403


async def test_create_team_with_valid_members(client: AsyncClient) -> None:
    room_data = await _create_room(client)
    invite_code = room_data["room"]["invite_code"]
    admin_token = room_data["admin_token"]
    admin_membership_id = room_data["membership"]["id"]

    marta = await _join(client, invite_code, "Marta")

    game = await client.post(
        f"/rooms/{room_data['room']['id']}/games",
        json={"name": "Agosto 2026"},
        headers=_auth(admin_token),
    )
    game_id = game.json()["id"]

    response = await client.post(
        f"/games/{game_id}/teams",
        json={
            "name": "Equipo Coral",
            "member_1_id": admin_membership_id,
            "member_2_id": marta["membership"]["id"],
        },
        headers=_auth(admin_token),
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Equipo Coral"


async def test_create_team_rejects_duplicate_member(client: AsyncClient) -> None:
    room_data = await _create_room(client)
    admin_token = room_data["admin_token"]
    admin_membership_id = room_data["membership"]["id"]

    game = await client.post(
        f"/rooms/{room_data['room']['id']}/games",
        json={"name": "Agosto 2026"},
        headers=_auth(admin_token),
    )
    game_id = game.json()["id"]

    response = await client.post(
        f"/games/{game_id}/teams",
        json={
            "name": "Equipo Coral",
            "member_1_id": admin_membership_id,
            "member_2_id": admin_membership_id,
        },
        headers=_auth(admin_token),
    )

    assert response.status_code == 422


async def test_create_team_rejects_member_from_another_room(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")

    game = await client.post(
        f"/rooms/{room_a['room']['id']}/games",
        json={"name": "Agosto 2026"},
        headers=_auth(room_a["admin_token"]),
    )
    game_id = game.json()["id"]

    response = await client.post(
        f"/games/{game_id}/teams",
        json={
            "name": "Equipo Coral",
            "member_1_id": room_a["membership"]["id"],
            "member_2_id": room_b["membership"]["id"],
        },
        headers=_auth(room_a["admin_token"]),
    )

    assert response.status_code == 422
