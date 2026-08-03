from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.services.exceptions import (
    GameNotFoundError,
    InvalidAdminPinError,
    InvalidInviteCodeError,
    InvalidTeamMembersError,
    MembershipNotFoundError,
    RoomNotFoundError,
)

_STATUS_BY_EXCEPTION = {
    RoomNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidInviteCodeError: status.HTTP_404_NOT_FOUND,
    MembershipNotFoundError: status.HTTP_404_NOT_FOUND,
    GameNotFoundError: status.HTTP_404_NOT_FOUND,
    InvalidAdminPinError: status.HTTP_401_UNAUTHORIZED,
    InvalidTeamMembersError: status.HTTP_422_UNPROCESSABLE_ENTITY,
}


def register_exception_handlers(app: FastAPI) -> None:
    for exc_type, http_status in _STATUS_BY_EXCEPTION.items():

        def _handler(request: Request, exc: Exception, _status: int = http_status) -> JSONResponse:
            return JSONResponse(status_code=_status, content={"detail": str(exc)})

        app.add_exception_handler(exc_type, _handler)
