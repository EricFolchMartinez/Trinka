from httpx import AsyncClient


async def _create_room(client: AsyncClient, name: str = "Viaje Costa Brava") -> dict:
    response = await client.post("/rooms", json={"name": name, "admin_display_name": "Eric", "admin_pin": "1234"})
    assert response.status_code == 201
    return response.json()


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def test_create_equipo_challenge(client: AsyncClient) -> None:
    room = await _create_room(client)
    response = await client.post(
        f"/rooms/{room['room']['id']}/challenges",
        json={"title": "Carrera de sacos", "rarity": "epico", "mode": "equipo", "enabled_formats": []},
        headers=_auth(room["admin_token"]),
    )
    assert response.status_code == 201
    data = response.json()
    assert data["mode"] == "equipo"
    assert data["enabled_formats"] == []
    assert data["active"] is True


async def test_create_individual_challenge_with_formats(client: AsyncClient) -> None:
    room = await _create_room(client)
    response = await client.post(
        f"/rooms/{room['room']['id']}/challenges",
        json={
            "title": "Pulso",
            "rarity": "mitico",
            "mode": "individual",
            "enabled_formats": ["1v1", "ffa"],
        },
        headers=_auth(room["admin_token"]),
    )
    assert response.status_code == 201
    data = response.json()
    assert set(data["enabled_formats"]) == {"1v1", "ffa"}


async def test_equipo_challenge_rejects_enabled_formats(client: AsyncClient) -> None:
    room = await _create_room(client)
    response = await client.post(
        f"/rooms/{room['room']['id']}/challenges",
        json={"title": "X", "rarity": "comun", "mode": "equipo", "enabled_formats": ["2v2"]},
        headers=_auth(room["admin_token"]),
    )
    assert response.status_code == 422


async def test_individual_challenge_requires_at_least_one_format(client: AsyncClient) -> None:
    room = await _create_room(client)
    response = await client.post(
        f"/rooms/{room['room']['id']}/challenges",
        json={"title": "X", "rarity": "comun", "mode": "individual", "enabled_formats": []},
        headers=_auth(room["admin_token"]),
    )
    assert response.status_code == 422


async def test_create_challenge_requires_admin_token(client: AsyncClient) -> None:
    room = await _create_room(client)
    response = await client.post(
        f"/rooms/{room['room']['id']}/challenges",
        json={"title": "X", "rarity": "comun", "mode": "equipo", "enabled_formats": []},
        headers=_auth(room["player_token"]),
    )
    assert response.status_code == 403


async def test_list_challenges_for_room(client: AsyncClient) -> None:
    room = await _create_room(client)
    await client.post(
        f"/rooms/{room['room']['id']}/challenges",
        json={"title": "X", "rarity": "comun", "mode": "equipo", "enabled_formats": []},
        headers=_auth(room["admin_token"]),
    )

    response = await client.get(f"/rooms/{room['room']['id']}/challenges", headers=_auth(room["player_token"]))
    assert response.status_code == 200
    assert len(response.json()) == 1


async def test_list_challenges_from_another_room_forbidden(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")

    response = await client.get(f"/rooms/{room_b['room']['id']}/challenges", headers=_auth(room_a["player_token"]))
    assert response.status_code == 403


async def test_patch_challenge_deactivates_it(client: AsyncClient) -> None:
    room = await _create_room(client)
    created = await client.post(
        f"/rooms/{room['room']['id']}/challenges",
        json={"title": "X", "rarity": "comun", "mode": "equipo", "enabled_formats": []},
        headers=_auth(room["admin_token"]),
    )
    challenge_id = created.json()["id"]

    response = await client.patch(
        f"/challenges/{challenge_id}", json={"active": False}, headers=_auth(room["admin_token"])
    )
    assert response.status_code == 200
    assert response.json()["active"] is False


async def test_patch_challenge_with_wrong_room_admin_token_forbidden(client: AsyncClient) -> None:
    room_a = await _create_room(client, "Sala A")
    room_b = await _create_room(client, "Sala B")
    created = await client.post(
        f"/rooms/{room_a['room']['id']}/challenges",
        json={"title": "X", "rarity": "comun", "mode": "equipo", "enabled_formats": []},
        headers=_auth(room_a["admin_token"]),
    )
    challenge_id = created.json()["id"]

    response = await client.patch(
        f"/challenges/{challenge_id}", json={"active": False}, headers=_auth(room_b["admin_token"])
    )
    assert response.status_code == 403
