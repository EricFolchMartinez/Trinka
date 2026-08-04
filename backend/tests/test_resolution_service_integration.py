from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.challenge import ChallengeMode, MatchFormat, Rarity
from app.models.challenge_instance import ChallengeInstanceStatus
from app.models.chest import ChestInstance, ChestStatus, ChestType
from app.models.score_ledger import ScoreboardType, ScoreLedger
from app.repositories.sqlalchemy_challenge_instance_repository import SqlAlchemyChallengeInstanceRepository
from app.repositories.sqlalchemy_challenge_repository import SqlAlchemyChallengeRepository
from app.repositories.sqlalchemy_chest_repository import SqlAlchemyChestRepository
from app.repositories.sqlalchemy_game_repository import SqlAlchemyGameRepository
from app.repositories.sqlalchemy_room_repository import SqlAlchemyRoomRepository
from app.schemas.challenge_instance import ProposeResultIn
from app.services.challenge_instance_service import ChallengeInstanceService
from app.services.challenge_service import ChallengeService
from app.services.exceptions import (
    EmptyChallengePoolError,
    GameNotReadyForChallengesError,
    InvalidChallengeInstanceStateError,
    InvalidResultPayloadError,
    UnauthorizedResultActionError,
)
from app.services.game_service import GameService
from app.services.room_service import RoomService


class Harness:
    def __init__(self, session: AsyncSession) -> None:
        self.room_repo = SqlAlchemyRoomRepository(session)
        self.game_repo = SqlAlchemyGameRepository(session)
        self.challenge_repo = SqlAlchemyChallengeRepository(session)
        self.chest_repo = SqlAlchemyChestRepository(session)
        self.instance_repo = SqlAlchemyChallengeInstanceRepository(session)

        self.room_service = RoomService(self.room_repo)
        self.game_service = GameService(self.game_repo, self.room_repo)
        self.challenge_service = ChallengeService(self.challenge_repo)
        self.instance_service = ChallengeInstanceService(
            self.instance_repo, self.challenge_repo, self.chest_repo, self.game_repo, self.challenge_service
        )
        self.session = session

    async def setup_game_with_teams(self):
        room, p1 = await self.room_service.create_room(name="Viaje", admin_display_name="P1", admin_pin="1234")
        _, p2 = await self.room_service.join_room(invite_code=room.invite_code, display_name="P2")
        _, p3 = await self.room_service.join_room(invite_code=room.invite_code, display_name="P3")
        _, p4 = await self.room_service.join_room(invite_code=room.invite_code, display_name="P4")

        game = await self.game_service.create_game(room_id=room.id, name="Agosto 2026", timezone="Europe/Madrid")
        team_a = await self.game_service.create_team(game=game, name="A", member_1_id=p1.id, member_2_id=p2.id)
        team_b = await self.game_service.create_team(game=game, name="B", member_1_id=p3.id, member_2_id=p4.id)

        game = await self.game_repo.get_game_by_id(game.id)
        return room, game, team_a, team_b, (p1, p2, p3, p4)

    async def opened_chest(self, game_id, rarity: Rarity, player_id=None) -> ChestInstance:
        chest = ChestInstance(
            game_id=game_id,
            type=ChestType.PERSONAL if player_id else ChestType.BONUS,
            player_id=player_id,
            chest_date=date.today(),
            status=ChestStatus.ABIERTO,
            current_level=rarity,
            taps_done=4,
        )
        return await self.chest_repo.add_chest(chest)


@pytest.fixture
def harness(db_session: AsyncSession) -> Harness:
    return Harness(db_session)


async def test_equipo_challenge_full_flow_writes_correct_ledger(harness: Harness) -> None:
    room, game, team_a, team_b, (p1, p2, p3, p4) = await harness.setup_game_with_teams()

    challenge = await harness.challenge_service.create_challenge(
        room_id=room.id, title="Carrera de sacos", description=None, rarity=Rarity.EPICO,
        mode=ChallengeMode.EQUIPO, enabled_formats=[],
    )
    chest = await harness.opened_chest(game.id, Rarity.EPICO, player_id=p1.id)

    instance, pool_low = await harness.instance_service.create_from_chest(chest=chest, room_id=room.id)
    assert pool_low is False
    assert instance.challenge_id == challenge.id
    assert instance.resolved_format is MatchFormat.EQUIPO
    assert len(instance.participants) == 4

    side_a_ids = {p.player_id for p in instance.participants if p.side == "side_a"}
    side_b_ids = {p.player_id for p in instance.participants if p.side == "side_b"}
    assert side_a_ids == {team_a.member_1_id, team_a.member_2_id}
    assert side_b_ids == {team_b.member_1_id, team_b.member_2_id}

    instance = await harness.instance_service.propose_result(
        instance_id=instance.id, proposer=p1, payload=ProposeResultIn(outcome="side_a")
    )
    assert instance.status is ChallengeInstanceStatus.PENDIENTE_CONFIRMACION

    # p2 es compañero de equipo de p1 (el proponente): no puede confirmar.
    with pytest.raises(UnauthorizedResultActionError):
        await harness.instance_service.confirm_result(instance_id=instance.id, confirmer=p2)

    instance = await harness.instance_service.confirm_result(instance_id=instance.id, confirmer=p3)
    assert instance.status is ChallengeInstanceStatus.CONFIRMADO

    # pot épico = 20: ganador 20/2=10 c/u, perdedor round(20*0.25/2)=2 c/u
    players = instance.points_awarded["players"]
    assert players[str(p1.id)] == 10
    assert players[str(p2.id)] == 10
    assert players[str(p3.id)] == 2
    assert players[str(p4.id)] == 2

    teams = instance.points_awarded["teams"]
    assert teams[str(team_a.id)] == 20
    assert teams[str(team_b.id)] == 4

    ledger_rows = (
        await harness.session.execute(select(ScoreLedger).where(ScoreLedger.challenge_instance_id == instance.id))
    ).scalars().all()
    assert len(ledger_rows) == 6
    individual_total = sum(r.points for r in ledger_rows if r.scoreboard is ScoreboardType.INDIVIDUAL)
    team_total = sum(r.points for r in ledger_rows if r.scoreboard is ScoreboardType.EQUIPO)
    assert individual_total == team_total == 24


async def test_uno_vs_uno_challenge_uses_actual_assigned_pairings(harness: Harness) -> None:
    room, game, team_a, team_b, (p1, p2, p3, p4) = await harness.setup_game_with_teams()

    await harness.challenge_service.create_challenge(
        room_id=room.id, title="Pulso", description=None, rarity=Rarity.MITICO,
        mode=ChallengeMode.INDIVIDUAL, enabled_formats=[MatchFormat.UNO_VS_UNO],
    )
    chest = await harness.opened_chest(game.id, Rarity.MITICO, player_id=p2.id)

    instance, _ = await harness.instance_service.create_from_chest(chest=chest, room_id=room.id)
    assert instance.resolved_format is MatchFormat.UNO_VS_UNO

    by_side = {p.side: p.player_id for p in instance.participants}
    assert set(by_side) == {"duel_1_a", "duel_1_b", "duel_2_a", "duel_2_b"}

    instance = await harness.instance_service.propose_result(
        instance_id=instance.id, proposer=p1, payload=ProposeResultIn(duel_outcomes=["side_a", "draw"])
    )
    other = next(p for p in (p1, p2, p3, p4) if p.id != p1.id)
    instance = await harness.instance_service.confirm_result(instance_id=instance.id, confirmer=other)

    # pot mítico = 60, medio pot = 30: ganador 30, perdedor round(30*0.25)=8, empate round(30*0.5)=15
    players = instance.points_awarded["players"]
    assert players[str(by_side["duel_1_a"])] == 30
    assert players[str(by_side["duel_1_b"])] == 8
    assert players[str(by_side["duel_2_a"])] == 15
    assert players[str(by_side["duel_2_b"])] == 15


async def test_ffa_result_must_include_exactly_the_four_participants(harness: Harness) -> None:
    room, game, team_a, team_b, (p1, p2, p3, p4) = await harness.setup_game_with_teams()

    await harness.challenge_service.create_challenge(
        room_id=room.id, title="Sprint", description=None, rarity=Rarity.RARO,
        mode=ChallengeMode.INDIVIDUAL, enabled_formats=[MatchFormat.TODOS_CONTRA_TODOS],
    )
    chest = await harness.opened_chest(game.id, Rarity.RARO, player_id=p3.id)
    instance, _ = await harness.instance_service.create_from_chest(chest=chest, room_id=room.id)

    with pytest.raises(InvalidResultPayloadError):
        await harness.instance_service.propose_result(
            instance_id=instance.id, proposer=p1, payload=ProposeResultIn(ranking=[p1.id, p2.id, p3.id, p1.id])
        )

    ranking = [p.player_id for p in instance.participants]
    instance = await harness.instance_service.propose_result(
        instance_id=instance.id, proposer=p1, payload=ProposeResultIn(ranking=ranking)
    )
    instance = await harness.instance_service.confirm_result(instance_id=instance.id, confirmer=p2)

    # pot raro = 10 -> [10, 6, 4, 2]
    players = instance.points_awarded["players"]
    assert [players[str(pid)] for pid in ranking] == [10, 6, 4, 2]


async def test_cannot_confirm_before_propose(harness: Harness) -> None:
    room, game, team_a, team_b, (p1, p2, p3, p4) = await harness.setup_game_with_teams()
    await harness.challenge_service.create_challenge(
        room_id=room.id, title="X", description=None, rarity=Rarity.COMUN, mode=ChallengeMode.EQUIPO, enabled_formats=[]
    )
    chest = await harness.opened_chest(game.id, Rarity.COMUN, player_id=p1.id)
    instance, _ = await harness.instance_service.create_from_chest(chest=chest, room_id=room.id)

    with pytest.raises(InvalidChallengeInstanceStateError):
        await harness.instance_service.confirm_result(instance_id=instance.id, confirmer=p2)


async def test_cannot_propose_twice(harness: Harness) -> None:
    room, game, team_a, team_b, (p1, p2, p3, p4) = await harness.setup_game_with_teams()
    await harness.challenge_service.create_challenge(
        room_id=room.id, title="X", description=None, rarity=Rarity.COMUN, mode=ChallengeMode.EQUIPO, enabled_formats=[]
    )
    chest = await harness.opened_chest(game.id, Rarity.COMUN, player_id=p1.id)
    instance, _ = await harness.instance_service.create_from_chest(chest=chest, room_id=room.id)

    await harness.instance_service.propose_result(instance_id=instance.id, proposer=p1, payload=ProposeResultIn(outcome="side_a"))
    with pytest.raises(InvalidChallengeInstanceStateError):
        await harness.instance_service.propose_result(instance_id=instance.id, proposer=p2, payload=ProposeResultIn(outcome="side_b"))


async def test_pool_recycles_and_flags_low_when_exhausted(harness: Harness) -> None:
    room, game, team_a, team_b, (p1, p2, p3, p4) = await harness.setup_game_with_teams()
    only_challenge = await harness.challenge_service.create_challenge(
        room_id=room.id, title="Única", description=None, rarity=Rarity.RARO, mode=ChallengeMode.EQUIPO, enabled_formats=[]
    )

    chest_1 = await harness.opened_chest(game.id, Rarity.RARO, player_id=p1.id)
    instance_1, pool_low_1 = await harness.instance_service.create_from_chest(chest=chest_1, room_id=room.id)
    assert pool_low_1 is False
    assert instance_1.challenge_id == only_challenge.id

    chest_2 = await harness.opened_chest(game.id, Rarity.RARO, player_id=p2.id)
    instance_2, pool_low_2 = await harness.instance_service.create_from_chest(chest=chest_2, room_id=room.id)
    assert pool_low_2 is True  # ya no quedan retos raro sin jugar en esta partida: recicla
    assert instance_2.challenge_id == only_challenge.id


async def test_empty_pool_for_rarity_raises(harness: Harness) -> None:
    room, game, team_a, team_b, (p1, p2, p3, p4) = await harness.setup_game_with_teams()
    chest = await harness.opened_chest(game.id, Rarity.LEGENDARIO, player_id=p1.id)

    with pytest.raises(EmptyChallengePoolError):
        await harness.instance_service.create_from_chest(chest=chest, room_id=room.id)


async def test_game_without_two_teams_cannot_resolve_challenges(db_session: AsyncSession) -> None:
    harness = Harness(db_session)
    room, p1 = await harness.room_service.create_room(name="Viaje", admin_display_name="P1", admin_pin="1234")
    game = await harness.game_service.create_game(room_id=room.id, name="Sin equipos", timezone="Europe/Madrid")
    await harness.challenge_service.create_challenge(
        room_id=room.id, title="X", description=None, rarity=Rarity.COMUN, mode=ChallengeMode.EQUIPO, enabled_formats=[]
    )
    chest = await harness.opened_chest(game.id, Rarity.COMUN, player_id=p1.id)

    with pytest.raises(GameNotReadyForChallengesError):
        await harness.instance_service.create_from_chest(chest=chest, room_id=room.id)
