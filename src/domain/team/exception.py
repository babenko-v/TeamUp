from domain.shared.exception import DomainBaseException

class UserAlreadyMemberTeamException(DomainBaseException):
    pass

class ExceededLimitMembersException(DomainBaseException):
    pass

class InsufficientMemberRolesException(DomainBaseException):
    pass
