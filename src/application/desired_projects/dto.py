import uuid
from typing import Optional, Set

from pydantic import BaseModel, Field, HttpUrl

from domain.shared.enum import TechnologyEnum

        ### BASE MODEL DTO  ###
class DesiredProjectDTO(BaseModel):
    id: uuid.UUID

    description: str
    duration: Optional[int] = None
    amount_of_people: Optional[int] = None
    stack_technologies: Set[TechnologyEnum]
    owner_id: uuid.UUID

    class Config:
        from_attributes = True


        ### CRUD DTO ###
class DesiredProjectCreateDTO(BaseModel):
    description: str
    duration: Optional[int] = None
    amount_of_people: Optional[int] = None
    stack_technologies: Set[TechnologyEnum]


class DesiredProjectUpdateDTO(BaseModel):
    description: str
    duration: Optional[int] = None
    amount_of_people: Optional[int] = None
    stack_technologies: Set[TechnologyEnum]
