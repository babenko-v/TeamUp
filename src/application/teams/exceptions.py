from application.shared.exceptions import BaseHandleException

class TooManyTeamException(BaseHandleException):
    pass

class UserIsAlreadyMemberTeamException(TooManyTeamException):
    pass