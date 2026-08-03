from httpx import AsyncClient


async def _create_room(client: AsyncClient, name: str = "Viaje Costa Brava") -> dict:
    response = await client.post(
        "/rooms",
        json={"name": name, "admin_display_name": "Eric", "admin_pin": "1234"},
    )
    assert response.status_code == 201
    return response.json()


async def test_create_room_returns_room_membership_and_tokens(client: AsyncClient) -> None:
    data = await _create_room(client)

    assert data["room"]["name"] == "Viaje Costa Brava"
    assert data["room"]["invite_code"]
    assert data["membership"]["display_name"] == "Eric"
    assert data["player_token"]
    assert data["admin_token"]


async def test_join_room_with_valid_code(client: AsyncClient) -> None:
    room_data = await _create_room(client)
    invite_code = room_data["room"]["invite_code"]

    response = await client.post(f"/rooms/{invite_code}/join", json={"display_name": "Marta"})

    assert response.status_code == 201
    data = response.json()
    assert data["room"]["id"] == room_data["room"]["id"]
    assert data["membership"]["display_name"] == "Marta"
    assert data["membership"]["id"] != room_data["membership"]["id"]


async def test_join_room_with_invalid_code_returns_404(client: AsyncClient) -> None:
    response = await client.post("/rooms/NOEXIST/join", json={"display_name": "Marta"})
    assert response.status_code == 404


async def test_get_my_room_with_player_token(client: AsyncClient) -> None:
    room_data = await _create_room(client)
    token = room_data["player_token"]

    response = await client.get("/rooms/mine", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    data = response.json()
    assert data["room"]["id"] == room_data["room"]["id"]
    assert data["my_membership"]["display_name"] == "Eric"


async def test_get_my_room_without_token_returns_401(client: AsyncClient) -> None:
    response = await client.get("/rooms/mine")
    assert response.status_code == 401


async def test_admin_login_success(client: AsyncClient) -> None:
    room_data = await _create_room(client)
    room_id = room_data["room"]["id"]

    response = await client.post(f"/rooms/{room_id}/admin/login", json={"admin_pin": "1234"})

    assert response.status_code == 200
    assert response.json()["admin_token"]


async def test_admin_login_wrong_pin_returns_401(client: AsyncClient) -> None:
    room_data = await _create_room(client)
    room_id = room_data["room"]["id"]

    response = await client.post(f"/rooms/{room_id}/admin/login", json={"admin_pin": "9999"})

    assert response.status_code == 401
