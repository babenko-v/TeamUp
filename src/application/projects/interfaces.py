import uuid
from abc import ABC, abstractmethod
from typing import Optional, List

from application.shared.interfaces import IGenericRepository
from domain.project.model import Project


class IProjectRepository(IGenericRepository[Project], ABC):

    @abstractmethod
    async def get_project_by_name(self, name: str) -> Optional[Project]:
        pass

    @abstractmethod
    async def exists_project_by_name(self, name: str) -> bool:
        pass

    @abstractmethod
    async def count_project_for_member(self, user_id: uuid.UUID, team_id: uuid.UUID) -> int:
        pass

    @abstractmethod
    async def count_project_for_team(self, team_id: uuid.UUID) -> int:
        pass

    @abstractmethod
    async def get_by_ids(self, user_ids: list[uuid.UUID]) -> dict[uuid.UUID, Project]:
        pass

    @abstractmethod
    async def get_by_user(self, user_id: uuid.UUID) -> List[Project]:
        pass


