from typing import Optional, Dict
import uuid

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import PointStruct

from infrastructure.search.interfaces import ISearchService


class QdrantService(ISearchService):
    def __init__(self, client: AsyncQdrantClient):
        self.client = client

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

    async def search_vector(self, collection_name: str, content: str, limit: Optional[int] = 3):
        # Mock until will be implemented conversion in embeddings
        query_vector = content

        search_result = await self.client.search(
            collection_name=collection_name,
            vector=query_vector,
            limit=limit
        )

        return [uuid.UUID(hit.id) for hit in search_result]