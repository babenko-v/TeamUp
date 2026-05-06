from typing import List, Optional

from pydantic import BaseModel


class GenerateProjectRequestDTO(BaseModel):
    tech_stack: List[str]
    learning_goals: str
    difficulty: str
    duration: int
    amount_of_ideas: Optional[int] = 1
    amount_of_members: Optional[int] = 1

class ProjectIdeaDTO(BaseModel):
    title: str
    short_description: str
    suggested_roles: List[str]
    key_features: List[str]

class AIProjectIdeasResponseDTO(BaseModel):
    ideas: List[ProjectIdeaDTO]