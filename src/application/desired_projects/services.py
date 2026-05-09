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

from domain.user.model import User as DomainUser
from domain.desired_project.model import DesiredProject as DomainDesiredProject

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


    async def create_desired_project(self, current_user: DomainUser, desired_project_data: DesiredProjectCreateDTO) -> DesiredProjectDTO:
        async with self.uow:
            desired_project_domain = DomainDesiredProject(
                id=uuid.uuid4(),
                owner_id=current_user.id,
                amount_of_people=desired_project_data.amount_of_people,
                description=desired_project_data.description,
                initial_stack_technologies=desired_project_data.technologies,
                duration=desired_project_data.duration,
            )

            await self.uow.desired_projects.add(desired_project_domain)

            desired_project = DesiredProjectDTO.from_domain(desired_project_domain)

            return desired_project


    async def update_desired_project(self, current_user: DomainUser, desired_project_id: uuid.UUID,
                             update_data: DesiredProjectUpdateDTO) -> Optional[DesiredProjectDTO]:
        async with self.uow:
            desired_project = await self.uow.desired_projects.get_by_id(desired_project_id)

            if not desired_project:
                raise NotFoundException("Information about desired project not found")

            update_dict = update_data.model_dump(exclude_unset=True)
            desired_project.update(**update_dict)

            await self.uow.desired_projects.update(desired_project)

            desired_project = DesiredProjectDTO.from_domain(desired_project)

            return desired_project

    async def delete_desired_project(self, current_user: DomainUser, desired_project_ids: List[uuid.UUID]) -> None:
        async with self.uow:
            for desired_project_id in desired_project_ids:
                desired_project = await self.uow.desired_projects.get_by_id(desired_project_id)
                if not desired_project:
                    raise NotFoundException("Information about desired project not found")

                await self.uow.desired_projects.delete(desired_project_id)
