import uuid

from app.schemas.scoreboard import ScoreboardEntry
from app.services.scoreboard_service import ScoreboardService

T1, T2 = uuid.uuid4(), uuid.uuid4()


def test_teams_are_tied_when_points_match() -> None:
    board = [ScoreboardEntry(id=T1, name="A", points=10), ScoreboardEntry(id=T2, name="B", points=10)]
    assert ScoreboardService.teams_are_tied(board) is True


def test_teams_are_not_tied_when_points_differ() -> None:
    board = [ScoreboardEntry(id=T1, name="A", points=12), ScoreboardEntry(id=T2, name="B", points=10)]
    assert ScoreboardService.teams_are_tied(board) is False


def test_teams_are_tied_requires_exactly_two_entries() -> None:
    assert ScoreboardService.teams_are_tied([]) is False
    assert ScoreboardService.teams_are_tied([ScoreboardEntry(id=T1, name="A", points=0)]) is False
