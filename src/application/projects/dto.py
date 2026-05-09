import uuid
from typing import Optional, Set, List

from pydantic import BaseModel, Field, HttpUrl

from domain.project.enum import ProjectParticipantRoleEnum, StatusProjectEnum
from domain.shared.enum import TechnologyEnum


        ### BASE MODEL DTO  ###
class ProjectDTO(BaseModel):

    id: uuid.UUID
    name: str
    description: Optional[str] = None
    logo: Optional[str] = None
    url_project: Optional[str] = None
    status: StatusProjectEnum
    duration: int
    team_id: uuid.UUID
    stack_technologies: Set[TechnologyEnum]

    class Config:
        from_attributes = True


        ### CRUD DTO ###
class ProjectCreateDTO(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    team_id: uuid.UUID
    description: str
    logo: Optional[str] = None
    url_project: Optional[str] = None
    duration: int
    stack_technologies: Set[TechnologyEnum]

class ProjectUpdateDTO(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    logo: Optional[str] = None
    url_project: Optional[str] = None
    status: Optional[StatusProjectEnum] = None
    duration: Optional[int] = None


        ### TECHNOLOGIES DTO ###
class AddTechnologyDTO(BaseModel):
    project_id: uuid.UUID
    technology: TechnologyEnum

class RemoveTechnologyDTO(BaseModel):
    project_id: uuid.UUID
    technology: TechnologyEnum

class SetTechnologiesDTO(BaseModel):
    project_id: uuid.UUID
    technologies: Set[TechnologyEnum]


        ### PARTICIPANTS' ROLES DTO ###
class AssignProjectRoleDTO(BaseModel):
    user_id: uuid.UUID
    role_to_assign: ProjectParticipantRoleEnum

class RevokeProjectRoleDTO(BaseModel):
    user_id: uuid.UUID
    role_to_revoke: ProjectParticipantRoleEnum

class SetProjectRolesDTO(BaseModel):
    user_id: uuid.UUID
    roles: Set[ProjectParticipantRoleEnum] = Field(..., min_length=1)


        ### PARTICIPANTS DTO ###
class AddProjectParticipantDTO(BaseModel):
    user_id: uuid.UUID
    roles: Set[ProjectParticipantRoleEnum] = Field(..., min_length=1)

class BatchAddParticipantsDTO(BaseModel):
    project_id: uuid.UUID
    participants: List[AddProjectParticipantDTO]

class BatchRemoveParticipantsDTO(BaseModel):
    project_id: uuid.UUID
    user_ids: List[uuid.UUID]


       ### OTHERS DTO ###

class SearchProjectDTO(BaseModel):
    customer_request: str = Field(..., min_length=3, max_length=200)
    amount_projects: int = Optional[Field(..., min_length=1, max_length=10, default=3)]
    is_active: Optional[bool] = None
