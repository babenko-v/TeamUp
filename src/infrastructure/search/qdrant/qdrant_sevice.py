from typing import Optional, Dict, List
import uuid

from braintree.exceptions import NotFoundError
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import PointStruct, Filter

from infrastructure.search.interfaces import ISearchService
from infrastructure.ai.interfaces import IAIGateway


class QdrantService(ISearchService):
    def __init__(self, client: AsyncQdrantClient):
        self.client = client
        self.ai_service: IAIGateway

    async def upsert_vector(self,
                            collection_name: str,
                            point_id: uuid.UUID,
                            content: str,
                            payload: Optional[Dict] = None):
        # Mock until will be implemented conversion in embeddings

        vector = content

        await self.client.upsert(
            collection_name=collection_name,
            points=PointStruct(
                id=point_id,
                vector=vector,
                payload=payload
            )
        )

    async def search_vector(self, collection_name: str,
                            customer_request: str,
                            query_filter: Optional[Filter] = None,
                            limit: Optional[int] = 3):
        # Mock until will be implemented conversion in embeddings
        query_vector = customer_request

        search_result = await self.client.search(
            collection_name=collection_name,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=limit
        )

        return [hit.id for hit in search_result]

    async def delete_vector(self, collection_name: str, points_ids: List[uuid.UUID]):
        try:
            await self.client.delete(
                collection_name=collection_name,
                points_selector=points_ids
            )
        except Exception as e:
            raise ValueError(f"Failed to delete vector: {e}")