from dataclasses import dataclass
from typing import Optional

import openai


@dataclass
class OpenAIClientSettings:
    model: str
    api_key: str
    timeout: Optional[float] = None
