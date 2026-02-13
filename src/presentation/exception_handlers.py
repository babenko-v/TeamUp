from typing import Union

from fastapi import Request, status
from fastapi.responses import JSONResponse

from application.auth.exceptions import IncorrectLoginData
from application.projects.exceptions import TooManyParticipationException, TooManyProjectsException
from application.shared.exceptions import NotFoundException, AccessDeniedException, ValidationException, AlreadyExistsException
from application.teams.exceptions import TooManyTeamException


def create_error_response(status_code: int, message: str):
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "error",
            "code": status_code,
            "message": message
        }
    )


# --- Handlers ---

async def incorrect_login_handler(request: Request, exc: IncorrectLoginData):
    return create_error_response(status.HTTP_401_UNAUTHORIZED, str(exc))


async def not_found_handler(request: Request, exc: NotFoundException):
    return create_error_response(status.HTTP_404_NOT_FOUND, str(exc))


async def access_denied_handler(request: Request, exc: AccessDeniedException):
    return create_error_response(status.HTTP_403_FORBIDDEN, str(exc))


async def validation_handler(request: Request, exc: ValidationException):
    return create_error_response(status.HTTP_400_BAD_REQUEST, str(exc))


async def already_exists_handler(request: Request, exc: AlreadyExistsException):
    return create_error_response(status.HTTP_409_CONFLICT, str(exc))


async def limits_handler(request: Request,
                         exc: Union[TooManyParticipationException,
                         TooManyProjectsException,
                         TooManyTeamException]):
    return create_error_response(status.HTTP_409_CONFLICT, str(exc))


def setup_exception_handlers(app):
    app.add_exception_handler(IncorrectLoginData, incorrect_login_handler)
    app.add_exception_handler(NotFoundException, not_found_handler)
    app.add_exception_handler(AccessDeniedException, access_denied_handler)
    app.add_exception_handler(ValidationException, validation_handler)
    app.add_exception_handler(AlreadyExistsException, already_exists_handler)

    # Ліміти
    app.add_exception_handler(TooManyParticipationException, limits_handler)
    app.add_exception_handler(TooManyProjectsException, limits_handler)
    app.add_exception_handler(TooManyTeamException, limits_handler)