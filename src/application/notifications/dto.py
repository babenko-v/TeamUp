import uuid
from datetime import datetime
from typing import Optional, List, Set, Literal, Union
from typing_extensions import Annotated

from domain.notification.enum import (
    NotificationStatusEnum,
    NotificationTypeEnum,
    InviteNotificationStatusEnumResolutionEnum
)

from domain.team.enum import TeamRoleEnum
from domain.project.enum import ProjectParticipantRoleEnum

from pydantic import BaseModel, constr, Field


        ### BASE MODEL DTO  ###
class BaseNotificationDTO(BaseModel):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    is_read: bool = False
    status: Literal[NotificationStatusEnum.ACTIVE,
                    NotificationStatusEnum.REVOKED,
                    NotificationStatusEnum.ARCHIVED,
    ]

    class Config:
        from_attributes = True

class TextNotificationDTO(BaseNotificationDTO):
    type: Literal[NotificationTypeEnum.TEXT_MESSAGE]
    text: constr(min_length=3, max_length=500)


class TeamInviteNotificationDTO(BaseNotificationDTO):
    type: Literal[NotificationTypeEnum.TEAM_INVITE]
    team_id: uuid.UUID
    roles: List[TeamRoleEnum]

class ProjectInviteNotificationDTO(BaseNotificationDTO):
    type: Literal[NotificationTypeEnum.TEAM_INVITE]
    team_id: uuid.UUID
    team_id: uuid.UUID
    roles: List[ProjectParticipantRoleEnum]

NotificationDTO = Annotated[
    Union[TextNotificationDTO, TeamInviteNotificationDTO, ProjectInviteNotificationDTO],
    Field(discriminator="type")
]



        ### CREATE MODEL DTO  ###
class BaseCreateNotificationDTO(BaseModel):
    recipient_id: uuid.UUID
    sender_id: Optional[uuid.UUID] = None
    type: NotificationTypeEnum
    is_read: Optional[bool] = False

class CreateTextNotificationDTO(BaseCreateNotificationDTO):
    type: Literal[NotificationTypeEnum.TEXT_MESSAGE]
    text: str

class CreateTeamInviteDTO(BaseCreateNotificationDTO):
    type: Literal[NotificationTypeEnum.TEAM_INVITE]
    team_id: uuid.UUID
    roles: List[TeamRoleEnum]

class CreateProjectInviteDTO(BaseCreateNotificationDTO):
    type: Literal[NotificationTypeEnum.PROJECT_INVITE]
    project_id: uuid.UUID
    team_id: uuid.UUID
    roles: List[ProjectParticipantRoleEnum]


CreateNotificationDTO = Annotated[
    Union[CreateTextNotificationDTO, CreateTeamInviteDTO, CreateProjectInviteDTO],
    Field(discriminator="type")
]



        ### UPDATE MODEL DTO  ###
class BaseUpdateNotificationDTO(BaseModel):
    recipient_id: Optional[uuid.UUID] = None
    status: Optional[Literal[NotificationStatusEnum.ACTIVE,
    NotificationStatusEnum.REVOKED,
    NotificationStatusEnum.ARCHIVED,
    ]] = None
    type: NotificationTypeEnum

class UpdateTextNotificationDTO(BaseUpdateNotificationDTO):
    type: Literal[NotificationTypeEnum.TEXT_MESSAGE]
    text: Optional[str] = None

class UpdateTeamInviteDTO(BaseUpdateNotificationDTO):
    type: Literal[NotificationTypeEnum.TEAM_INVITE]
    team_id: Optional[uuid.UUID] = None
    roles: Optional[List[TeamRoleEnum]] = None

class UpdateProjectInviteDTO(BaseUpdateNotificationDTO):
    type: Literal[NotificationTypeEnum.PROJECT_INVITE]
    team_id: Optional[uuid.UUID] = None
    project_id: Optional[uuid.UUID] = None
    roles: Optional[List[ProjectParticipantRoleEnum]] = None


UpdateNotificationDTO = Annotated[
    Union[UpdateTextNotificationDTO, UpdateTeamInviteDTO, UpdateProjectInviteDTO],
    Field(discriminator="type")
]


        ### OTHER DTO  ###
class ResolveInviteDTO(BaseModel):
    action: Literal[InviteNotificationStatusEnumResolutionEnum.ACCEPTED,
                    InviteNotificationStatusEnumResolutionEnum.REJECTED,]