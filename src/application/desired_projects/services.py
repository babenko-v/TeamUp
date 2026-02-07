import uuid
from typing import List, Optional

from application.uow.interfaces import IUnitOfWork
from application.desired_projects.dto import (
    DesiredProjectDTO,
    DesiredProjectCreateDTO,
    DesiredProjectUpdateDTO
)
from application.projects.dto import (
    SetTechnologiesDTO,
    RemoveTechnologyDTO,
    AddTechnologyDTO
)

from application.shared.exceptions import NotFoundException

class DesiredProjectService:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow

    async def get_all_desired_projects(self) -> List[DesiredProjectDTO]:
        async with self.uow:
            desired_projects = await self.uow.desired_projects.get()
            return [DesiredProjectDTO.from_domain(desired_project) for desired_project in desired_projects]

    async def get_desired_project_by_id(self, desired_project_id: uuid.UUID) -> Optional[DesiredProjectDTO]:
        async with self.uow:
            desired_project = await self.uow.desired_projects.get_by_id(desired_project_id)
            if not desired_project:
                raise NotFoundException("Information about desired project not found")
            return DesiredProjectDTO.from_domain(desired_project)

    async def get_desired_projects_by_user(self, user_id: uuid.UUID) -> Optional[List[DesiredProjectDTO]]:
        async with self.uow:
            desired_projects = await self.uow.desired_projects.get_by_user(user_id)
            if not desired_projects:
                raise NotFoundException(f"Information about desired projects' user - {user_id} not found")
            return [DesiredProjectDTO.from_domain(desired_project) for desired_project in desired_projects]