from typing import List

from pydantic import BaseModel


class GenerateProjectRequestDTO(BaseModel):
    tech_stack: List[str]
    learning_goals: str
    difficulty: str
    duration: int

class ProjectIdeaDTO(BaseModel):
    title: str
    short_description: str
    suggested_roles: List[str]
    estimated_duration_weeks: int
    key_features: List[str]

class AIProjectIdeasResponseDTO(BaseModel):
    ideas: List[ProjectIdeaDTO]