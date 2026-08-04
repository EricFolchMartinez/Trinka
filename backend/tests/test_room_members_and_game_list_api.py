from httpx import AsyncClient


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def _create_room(client: AsyncClient, name: str = "Viaje") -> dict:
    response = await client.post(
        "/rooms", json={"name": name, "admin_display_name": "P1", "admin_pin": "1234"}
    )
    assert response.status_code == 201
    return response.json()


async def test_list_members_returns_everyone_in_join_order(client: AsyncClient) -> None:
    room = await _create_room(client)
    invite_code = room["room"]["invite_code"]
    await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P2"})
    await client.post(f"/rooms/{invite_code}/join", json={"display_name": "P3"})

    response = await client.get(
        f"/rooms/{room['room']['id']}/members", headers=_auth(room["player_token"])
    )

    assert response.status_code == 200
    names = [m["display_name"] for m in response.json()]
    assert names == ["P1", "P2", "P3"]


async def test_list_members_of_another_room_is_forbidden(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")

    response = await client.get(
        f"/rooms/{room_b['room']['id']}/members", headers=_auth(room_a["player_token"])
    )

    assert response.status_code == 403


async def test_list_members_requires_a_player_token(client: AsyncClient) -> None:
    room = await _create_room(client)
    response = await client.get(f"/rooms/{room['room']['id']}/members")
    assert response.status_code == 401


async def test_list_games_is_empty_for_a_new_room(client: AsyncClient) -> None:
    room = await _create_room(client)
    response = await client.get(
        f"/rooms/{room['room']['id']}/games", headers=_auth(room["player_token"])
    )
    assert response.status_code == 200
    assert response.json() == []


async def test_list_games_returns_created_games(client: AsyncClient) -> None:
    room = await _create_room(client)
    room_id = room["room"]["id"]

    for name in ("Costa Brava 2026", "Andorra 2027"):
        created = await client.post(
            f"/rooms/{room_id}/games", json={"name": name}, headers=_auth(room["admin_token"])
        )
        assert created.status_code == 201

    response = await client.get(f"/rooms/{room_id}/games", headers=_auth(room["player_token"]))

    assert response.status_code == 200
    names = {g["name"] for g in response.json()}
    assert names == {"Costa Brava 2026", "Andorra 2027"}
    assert all(g["status"] == "active" for g in response.json())


async def test_list_games_of_another_room_is_forbidden(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")

    response = await client.get(
        f"/rooms/{room_b['room']['id']}/games", headers=_auth(room_a["player_token"])
    )

    assert response.status_code == 403


async def test_list_games_does_not_leak_games_from_other_rooms(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")

    await client.post(
        f"/rooms/{room_a['room']['id']}/games",
        json={"name": "Solo de A"},
        headers=_auth(room_a["admin_token"]),
    )

    response = await client.get(
        f"/rooms/{room_b['room']['id']}/games", headers=_auth(room_b["player_token"])
    )

    assert response.json() == []
