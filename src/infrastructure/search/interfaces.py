from abc import ABC, abstractmethod
from typing import Optional, Dict, List
import uuid

from qdrant_client.models import Filter

class ISearchService(ABC):

    @abstractmethod
    async def upsert_vector(self, collection_name: str, point_id: uuid.UUID, content: str, payload: Optional[Dict] = None):
        pass

    @abstractmethod
    async def search_vector(self, collection_name: str,
                            customer_request : str,
                            query_filter: Optional[Filter] = None,
                            limit: Optional[int] = 3):
        pass

    @abstractmethod
    async def delete_vector(self, collection_name: str, points_ids: List[uuid.UUID]):
        pass