class DomainBaseException(Exception):
    """Базовий клас для всіх бізнес-помилок."""
    pass

class InvalidDataException(DomainBaseException):
    pass

class IncorrectOperationException(DomainBaseException):
    pass

class NotFoundException(DomainBaseException):
    pass


    ######   Exception for value object    ######

class ExceededLimitTechnologiesException(DomainBaseException):
    pass

class InsufficientTechnologiesException(DomainBaseException):
    pass

class TechnologyAlreadyInListException(DomainBaseException):
    pass
