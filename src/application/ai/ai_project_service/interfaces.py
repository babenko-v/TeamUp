from abc import ABC, abstractmethod

from application.ai.ai_project_service.dto import GenerateProjectRequestDTO, AIProjectIdeasResponseDTO

class IProjectAIService(ABC):
    @abstractmethod
    async def generate_project_ideas(self, request: GenerateProjectRequestDTO,
                                     response_from_modal: AIProjectIdeasResponseDTO = AIProjectIdeasResponseDTO)\
            -> AIProjectIdeasResponseDTO:
        pass