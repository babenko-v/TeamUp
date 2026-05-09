from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from domain.project.model import Project

class IProjectSearchAdapter(ABC):
    @abstractmethod
    async def index_project(self, project: Project):
        pass

    @abstractmethod
    async def search_project(self, customer_request: str, limit: Optional[int] = None, only_active: Optional[bool] = False):
        pass

    @abstractmethod
    async def delete_record_project(self, project_ids: List[uuid.UUID]):
        pass
