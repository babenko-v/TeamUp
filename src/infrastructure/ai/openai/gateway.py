from typing import Type

import openai

from infrastructure.ai.interfaces import IAIGateway, T
from infrastructure.ai.openai import OpenAIClientSettings

class OpenAIGateway(IAIGateway):
    def __init__(self, settings: OpenAIClientSettings):
        self.settings = settings

        self.client = openai.AsyncOpenAI(api_key=self.settings.api_key)

    async def generate_structured_data(self, system_prompt: str, user_prompt: str, response_model: T):
        try:

            completion = await self.client.beta.chat.completions.parse(
                model=self.settings.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                timeout=self.settings.timeout,
                response_format=response_model
            )


            return completion.choices[0].message.parsed

        except Exception as e:
            print(f"Error during making request to OpenAI: {e}")
            raise

