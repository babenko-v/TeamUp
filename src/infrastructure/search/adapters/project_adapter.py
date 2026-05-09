from typing import Optional, List
import uuid

from qdrant_client.models import Filter, FieldCondition, MatchValue

from domain.project.model import Project

from application.search.project_adapter import IProjectSearchAdapter

from infrastructure.search import ISearchService

class ProjectSearchAdapter(IProjectSearchAdapter):
    def __init__(self, search_service: ISearchService):
        self.search_service = search_service
        self.collection_name = 'projects'

    async def index_project(self, project: Project):

        await self.search_service.upsert_vector(
            collection_name=self.collection_name,
            point_id=project.id,
            content=project.description,
            payload={"is_active": project.is_active}
        )

    async def search_project(self,
                             customer_request: str,
                             limit: Optional[int] = None,
                             only_active: Optional[bool] = False) -> List[uuid.UUID]:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="is_active",
                    match=MatchValue(value=[only_active]),
                )
            ]
        )

        projects_ids = await self.search_service.search_vector(
            collection_name=self.collection_name,
            customer_request=customer_request,
            query_filter=query_filter,
            limit=limit

        )

        return projects_ids

    async def delete_record_project(self, project_ids: List[uuid.UUID]):
        await self.search_service.delete_vector(
            collection_name=self.collection_name,
            points_ids=project_ids
        )


