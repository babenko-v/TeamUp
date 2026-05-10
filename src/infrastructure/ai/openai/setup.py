from dataclasses import dataclass
from typing import Optional

import openai


@dataclass
class OpenAIClientSettings:
    api_key: str
    timeout: Optional[float] = None
