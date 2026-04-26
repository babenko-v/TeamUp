from application.shared.exceptions import BaseHandleException

class TooManyParticipationException(BaseHandleException):
    pass

class TooManyProjectsException(BaseHandleException):
    pass

class UserIsAlreadyParticipantProjectException(BaseHandleException):
    pass