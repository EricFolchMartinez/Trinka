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

    return {
        "room_id": room_id,
        "admin_token": admin_token,
        "game_id": game_id,
        "players": players,
        "team_a": team_a,
        "team_b": team_b,
    }


async def _play_and_confirm_challenge(client: AsyncClient, ctx: dict, tapper_index: int, outcome: str, confirmer_index: int) -> dict:
    tapper_token = ctx["players"][tapper_index]["player_token"]
    chest = (await client.get(f"/games/{ctx['game_id']}/chests/mine", headers=_auth(tapper_token))).json()
    last = None
    for _ in range(4):
        last = await client.post(f"/chests/{chest['id']}/tap", headers=_auth(tapper_token))
    instance_id = last.json()["challenge_instance"]["id"]

    await client.post(
        f"/challenge-instances/{instance_id}/propose-result",
        json={"outcome": outcome},
        headers=_auth(tapper_token),
    )
    confirm = await client.post(
        f"/challenge-instances/{instance_id}/confirm-result",
        headers=_auth(ctx["players"][confirmer_index]["player_token"]),
    )
    return confirm.json()


async def test_scoreboard_starts_at_zero_for_everyone(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    response = await client.get(f"/games/{ctx['game_id']}", headers=_auth(ctx["players"][0]["player_token"]))
    data = response.json()

    assert len(data["individual_scoreboard"]) == 4
    assert all(entry["points"] == 0 for entry in data["individual_scoreboard"])
    assert len(data["team_scoreboard"]) == 2
    assert all(entry["points"] == 0 for entry in data["team_scoreboard"])


async def test_scoreboard_reflects_confirmed_challenge_points(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    # p1 (índice 0) reporta que gana side_a (su propio equipo, team_a); confirma p3 (team_b)
    await _play_and_confirm_challenge(client, ctx, tapper_index=0, outcome="side_a", confirmer_index=2)

    response = await client.get(f"/games/{ctx['game_id']}", headers=_auth(ctx["players"][0]["player_token"]))
    data = response.json()

    team_points = {entry["id"]: entry["points"] for entry in data["team_scoreboard"]}
    assert team_points[ctx["team_a"]["id"]] > team_points[ctx["team_b"]["id"]]

    total_individual = sum(entry["points"] for entry in data["individual_scoreboard"])
    total_team = sum(entry["points"] for entry in data["team_scoreboard"])
    assert total_individual == total_team
    assert total_individual > 0


async def test_get_scoreboard_from_another_room_is_forbidden(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    other_room = (
        await client.post("/rooms", json={"name": "Otra", "admin_display_name": "X", "admin_pin": "1234"})
    ).json()

    response = await client.get(f"/games/{ctx['game_id']}", headers=_auth(other_room["player_token"]))
    assert response.status_code == 403


async def test_tiebreak_chest_is_created_lazily_and_is_idempotent(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    p1_token = ctx["players"][0]["player_token"]

    first = await client.get(f"/games/{ctx['game_id']}/tiebreak-chest", headers=_auth(p1_token))
    assert first.status_code == 200
    assert first.json()["status"] == "disponible"
    assert first.json()["winner_team_id"] is None

    second = await client.get(f"/games/{ctx['game_id']}/tiebreak-chest", headers=_auth(p1_token))
    assert second.json()["id"] == first.json()["id"]


async def test_tiebreak_chest_resolves_to_one_of_the_two_teams_after_four_taps(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    p1_token = ctx["players"][0]["player_token"]

    chest = (await client.get(f"/games/{ctx['game_id']}/tiebreak-chest", headers=_auth(p1_token))).json()

    for i in range(3):
        response = await client.post(f"/tiebreak-chests/{chest['id']}/tap", headers=_auth(p1_token))
        assert response.status_code == 200
        assert response.json()["status"] == "disponible"
        assert response.json()["winner_team_id"] is None
        assert response.json()["taps_done"] == i + 1

    final = await client.post(f"/tiebreak-chests/{chest['id']}/tap", headers=_auth(p1_token))
    data = final.json()
    assert data["status"] == "abierto"
    assert data["taps_done"] == 4
    assert data["winner_team_id"] in {ctx["team_a"]["id"], ctx["team_b"]["id"]}

    again = await client.post(f"/tiebreak-chests/{chest['id']}/tap", headers=_auth(p1_token))
    assert again.status_code == 409


async def test_tiebreak_chest_for_game_outside_your_room_is_forbidden(client: AsyncClient) -> None:
    ctx = await _setup_game_with_teams(client)
    other_room = (
        await client.post("/rooms", json={"name": "Otra", "admin_display_name": "X", "admin_pin": "1234"})
    ).json()

    response = await client.get(
        f"/games/{ctx['game_id']}/tiebreak-chest", headers=_auth(other_room["player_token"])
    )
    assert response.status_code == 403


async def test_tiebreak_chest_requires_two_teams(client: AsyncClient) -> None:
    room = (
        await client.post("/rooms", json={"name": "Sin equipos", "admin_display_name": "P1", "admin_pin": "1234"})
    ).json()
    game = (
        await client.post(
            f"/rooms/{room['room']['id']}/games", json={"name": "X"}, headers=_auth(room["admin_token"])
        )
    ).json()

    response = await client.get(f"/games/{game['id']}/tiebreak-chest", headers=_auth(room["player_token"]))
    assert response.status_code == 409
