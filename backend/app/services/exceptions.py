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


class ChallengeNotFoundError(DomainError):
    pass


class InvalidChallengeFormatsError(DomainError):
    pass


class EmptyChallengePoolError(DomainError):
    pass


class ChestNotFoundError(DomainError):
    pass


class InvalidChestTypeError(DomainError):
    pass


class ChestOwnershipError(DomainError):
    pass


class ChestAlreadyResolvedError(DomainError):
    pass


class ChestNotReservedError(DomainError):
    pass


class ChestAlreadyReservedError(DomainError):
    pass


class GameNotReadyForChallengesError(DomainError):
    pass


class ChallengeInstanceNotFoundError(DomainError):
    pass


class InvalidChallengeInstanceStateError(DomainError):
    pass


class InvalidResultPayloadError(DomainError):
    pass


class UnauthorizedResultActionError(DomainError):
    pass


class TiebreakChestNotFoundError(DomainError):
    pass


class TiebreakChestAlreadyResolvedError(DomainError):
    pass
