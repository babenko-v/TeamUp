from domain.shared.exception import DomainBaseException

class StatusAlreadyActiveException(DomainBaseException):
    pass

class UserAlreadyParticipantProjectException(DomainBaseException):
    pass

class ExceededLimitParticipantsException(DomainBaseException):
    pass

class ExceededLimitRolesException(DomainBaseException):
    pass

class InsufficientParticipantRolesException(DomainBaseException):
    pass