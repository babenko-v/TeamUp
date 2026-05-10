from typing import Optional

import openai

from infrastructure.ai.interfaces import IAIGateway, T
from infrastructure.ai.openai import OpenAIClientSettings

class OpenAIGateway(IAIGateway):
    def __init__(self, settings: OpenAIClientSettings):
        self.settings = settings

        self.client = openai.AsyncOpenAI(api_key=self.settings.api_key)

    async def generate_structured_data(self, system_prompt: str, user_prompt: str, response_model: T, model: Optional[str] = "gpt-5o") -> T:
        try:

            completion = await self.client.beta.chat.completions.parse(
                model=model,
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


    async def create_embeddings(self, content: str, model: Optional[str] = "text-embedding-3-small"):

        try:
            response = await self.client.embeddings.create(
                input=content,
                model="text-embedding-3-small"
            )
            return response.data[0].embedding

        except Exception as e:
            print(f"Error during making request to OpenAI: {e}")
            raise


