class DomainError(Exception):
    """Base para errores de negocio traducibles a respuestas HTTP en los routers."""


class RoomNotFoundError(DomainError):
    pass


class InvalidInviteCodeError(DomainError):
    pass


class MembershipNotFoundError(DomainError):
    pass


class InvalidAdminPinError(DomainError):
    pass


class GameNotFoundError(DomainError):
    pass


class InvalidTeamMembersError(DomainError):
    pass
