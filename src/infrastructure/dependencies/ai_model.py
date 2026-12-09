from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam


from src.config.env import settings


class AIModel:

    def __init__(self) -> None:
        self.client = OpenAI(base_url=settings.model_base_url, api_key="api_key_simulada")



    def send_messages(self, messages: list[ChatCompletionMessageParam]) -> str:
        """send message to ia model"""

        response = self.client.chat.completions.create(
            model=settings.model_name,
            response_format={"type": "json_object"},
            temperature=0.2,
            messages=messages,
        )

        return response.choices[0].message.content or ""
