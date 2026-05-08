from abc import ABC, abstractmethod
from typing import Optional, Dict
import uuid

class ISearchService(ABC):

    @abstractmethod
    async def upsert_vector(self, collection_name: str, point_id: uuid.UUID, content: str, payload: Optional[Dict] = None):
        pass

    @abstractmethod
    async def search_vector(self, collection_name: str, content: str, limit: Optional[int] = 3):
        pass