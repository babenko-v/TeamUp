from application.ai.ai_project_service import IProjectAIService
from application.ai.ai_project_service.dto import GenerateProjectRequestDTO, AIProjectIdeasResponseDTO

class AIProjectService:
    def __init__(self, ai_service: IProjectAIService):
        self.ai_service = ai_service

    async def retrieve_project_suggestions(self, request: GenerateProjectRequestDTO) -> AIProjectIdeasResponseDTO:

        suggestions = await self.ai_service.generate_project_ideas(request)

        return suggestions