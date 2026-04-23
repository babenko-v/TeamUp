from typing import Union

from fastapi import Request, status
from fastapi.responses import JSONResponse

from application.auth.exceptions import IncorrectLoginData
from application.projects.exceptions import TooManyParticipationException, TooManyProjectsException
from application.shared.exceptions import (
    NotFoundException as AppNotFoundException,
    AccessDeniedException,
    ValidationException,
    AlreadyExistsException
)
from application.teams.exceptions import (
    TooManyTeamException,
    UserIsAlreadyMemberTeamException as AppUserIsAlreadyMemberTeamException
)

from domain.shared.exception import (
    InvalidDataException,
    IncorrectOperationException,
    NotFoundException as DomainNotFoundException
)
from domain.user.exception import SamePasswordException
from domain.team.exception import (
    UserAlreadyMemberTeamException as DomainUserAlreadyMemberTeamException,
    ExceededLimitMembersException,
    InsufficientMemberRolesException
)
from domain.shared.exception import (
    ExceededLimitTechnologiesException,
    InsufficientTechnologiesException,
    TechnologyAlreadyInListException
)
from domain.project.exception import (
    UserAlreadyParticipantProjectException,
    ExceededLimitParticipantsException,
    ExceededLimitRolesException,
    InsufficientParticipantRolesException,
    StatusAlreadyActiveException
)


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

# 401 Unauthorized
async def incorrect_login_handler(request: Request, exc: IncorrectLoginData):
    return create_error_response(status.HTTP_401_UNAUTHORIZED, str(exc))


# 403 Forbidden
async def access_denied_handler(request: Request, exc: AccessDeniedException):
    return create_error_response(status.HTTP_403_FORBIDDEN, str(exc))


# 404 Not Found
async def not_found_handler(
        request: Request,
        exc: Union[AppNotFoundException, DomainNotFoundException]
):
    return create_error_response(status.HTTP_404_NOT_FOUND, str(exc))


# 400 Bad Request
async def bad_request_handler(
        request: Request,
        exc: Union[
            ValidationException,
            InvalidDataException,
            IncorrectOperationException,
            InsufficientParticipantRolesException,
            InsufficientTechnologiesException,
            InsufficientMemberRolesException,
            SamePasswordException
        ]
):
    return create_error_response(status.HTTP_400_BAD_REQUEST, str(exc))


# 409 Conflict
async def conflict_handler(
        request: Request,
        exc: Union[
            AlreadyExistsException,
                                    ###       Limits (Application)       ###
            TooManyParticipationException,
            TooManyProjectsException,
            TooManyTeamException,
                                    ###       Limits (Domain)       ###
            ExceededLimitParticipantsException,
            ExceededLimitRolesException,
            ExceededLimitTechnologiesException,
            ExceededLimitMembersException,
                                    ###       State conflict & duplicates       ###
            StatusAlreadyActiveException,
            UserAlreadyParticipantProjectException,
            DomainUserAlreadyMemberTeamException,
            AppUserIsAlreadyMemberTeamException,
            TechnologyAlreadyInListException
        ]
):
    return create_error_response(status.HTTP_409_CONFLICT, str(exc))


# --- Registration exception handlers  ---

def setup_exception_handlers(app):
    # 401
    app.add_exception_handler(IncorrectLoginData, incorrect_login_handler)

    # 403
    app.add_exception_handler(AccessDeniedException, access_denied_handler)

    # 404 (App + Domain)
    app.add_exception_handler(AppNotFoundException, not_found_handler)
    app.add_exception_handler(DomainNotFoundException, not_found_handler)

    # 400 (App + Domain)
    app.add_exception_handler(ValidationException, bad_request_handler)
    app.add_exception_handler(InvalidDataException, bad_request_handler)
    app.add_exception_handler(IncorrectOperationException, bad_request_handler)
    app.add_exception_handler(InsufficientParticipantRolesException, bad_request_handler)
    app.add_exception_handler(InsufficientTechnologiesException, bad_request_handler)
    app.add_exception_handler(InsufficientMemberRolesException, bad_request_handler)
    app.add_exception_handler(SamePasswordException, bad_request_handler)

    # 409 (App + Domain)
    app.add_exception_handler(AlreadyExistsException, conflict_handler)
    # App Limits
    app.add_exception_handler(TooManyParticipationException, conflict_handler)
    app.add_exception_handler(TooManyProjectsException, conflict_handler)
    app.add_exception_handler(TooManyTeamException, conflict_handler)
    # Domain Limits & Conflicts
    app.add_exception_handler(ExceededLimitParticipantsException, conflict_handler)
    app.add_exception_handler(ExceededLimitRolesException, conflict_handler)
    app.add_exception_handler(ExceededLimitTechnologiesException, conflict_handler)
    app.add_exception_handler(ExceededLimitMembersException, conflict_handler)
    app.add_exception_handler(StatusAlreadyActiveException, conflict_handler)
    app.add_exception_handler(UserAlreadyParticipantProjectException, conflict_handler)
    app.add_exception_handler(DomainUserAlreadyMemberTeamException, conflict_handler)
    app.add_exception_handler(AppUserIsAlreadyMemberTeamException, conflict_handler)
    app.add_exception_handler(TechnologyAlreadyInListException, conflict_handler)