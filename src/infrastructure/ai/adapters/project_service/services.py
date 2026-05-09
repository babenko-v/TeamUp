from application.ai.ai_project_service import IProjectAIService
from application.ai.ai_project_service.dto import GenerateProjectRequestDTO, AIProjectIdeasResponseDTO


from infrastructure.ai.adapters.project_service.prompts import system_prompt, template_user_prompt
from infrastructure.ai.interfaces import IAIGateway

class ProjectAIAdapter(IProjectAIService):
    def __init__(self, openai_gateway: IAIGateway):
        self.gateway = openai_gateway

    async def generate_project_ideas(self, request: GenerateProjectRequestDTO,
                                     response_from_modal: AIProjectIdeasResponseDTO = AIProjectIdeasResponseDTO) -> AIProjectIdeasResponseDTO:

        user_prompt = template_user_prompt.format(
            request.tech_stack,
            request.learning_goals,
            request.duration,
            request.difficulty,
            request.amount_of_ideas,
            request.amount_of_members
        )

        result_dto = await self.gateway.generate_structured_data(system_prompt=system_prompt,
                                                           user_prompt=user_prompt,
                                                           response_model=response_from_modal)

        return result_dto




