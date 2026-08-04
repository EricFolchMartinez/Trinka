from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.services.exceptions import (
    ChallengeInstanceNotFoundError,
    ChallengeNotFoundError,
    ChestAlreadyReservedError,
    ChestAlreadyResolvedError,
    ChestNotFoundError,
    ChestNotReservedError,
    ChestOwnershipError,
    EmptyChallengePoolError,
    GameNotFoundError,
    GameNotReadyForChallengesError,
    InvalidAdminPinError,
    InvalidChallengeFormatsError,
    InvalidChallengeInstanceStateError,
    InvalidChestTypeError,
    InvalidInviteCodeError,
    InvalidResultPayloadError,
    InvalidTeamMembersError,
    MembershipNotFoundError,
    RoomNotFoundError,
    TiebreakChestAlreadyResolvedError,
    TiebreakChestNotFoundError,
    UnauthorizedResultActionError,
)

_STATUS_BY_EXCEPTION = {
    RoomNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidInviteCodeError: status.HTTP_404_NOT_FOUND,
    MembershipNotFoundError: status.HTTP_404_NOT_FOUND,
    GameNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidAdminPinError: status.HTTP_401_UNAUTHORIZED,
    InvalidTeamMembersError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ChallengeNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidChallengeFormatsError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    EmptyChallengePoolError: status.HTTP_409_CONFLICT,
    ChestNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidChestTypeError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ChestOwnershipError: status.HTTP_403_FORBIDDEN,
    ChestAlreadyResolvedError: status.HTTP_409_CONFLICT,
    ChestNotReservedError: status.HTTP_409_CONFLICT,
    ChestAlreadyReservedError: status.HTTP_409_CONFLICT,
    GameNotReadyForChallengesError: status.HTTP_409_CONFLICT,
    ChallengeInstanceNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidChallengeInstanceStateError: status.HTTP_409_CONFLICT,
    InvalidResultPayloadError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    UnauthorizedResultActionError: status.HTTP_403_FORBIDDEN,
    TiebreakChestNotFoundError: status.HTTP_404_NOT_FOUND,
    TiebreakChestAlreadyResolvedError: status.HTTP_409_CONFLICT,
}


def register_exception_handlers(app: FastAPI) -> None:
    for exc_type, http_status in _STATUS_BY_EXCEPTION.items():

        def _handler(request: Request, exc: Exception, _status: int = http_status) -> JSONResponse:
            return JSONResponse(status_code=_status, content={"detail": str(exc)})

        app.add_exception_handler(exc_type, _handler)
