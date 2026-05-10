from abc import ABC, abstractmethod
from typing import TypeVar, Optional

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

class IAIGateway(ABC):
    @abstractmethod
    async def generate_structured_data(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: T,
        model: Optional[str]
    ) -> T:
        pass

    @abstractmethod
    async def create_embeddings(self, content: str, model: Optional[str] = None):
        pass