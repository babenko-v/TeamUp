from application.ai.ai_project_service import IProjectAIService
from application.ai.ai_project_service.dto import GenerateProjectRequestDTO, AIProjectIdeasResponseDTO


from infrastructure.ai.project_service.prompts import system_prompt, user_prompt
from infrastructure.ai.openai import OpenAIGateway

class ProjectAIAdapter(IProjectAIService):
    def __init__(self, openai_gateway: OpenAIGateway):
        self.gateway = openai_gateway

    async def generate_project_ideas(self, request: GenerateProjectRequestDTO,
                                     response_from_modal: AIProjectIdeasResponseDTO = AIProjectIdeasResponseDTO) -> AIProjectIdeasResponseDTO:

        result_dto = await self.gateway.generate_structured_data(system_prompt=system_prompt,
                                                           user_prompt=user_prompt,
                                                           response_model=response_from_modal)

        return result_dto




