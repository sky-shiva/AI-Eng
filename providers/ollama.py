import httpx
from providers.base import BaseProvider

OLLAMA_URL = "http://localhost:11434/api/chat"


class OllamaProvider(BaseProvider):

    async def generate_response(self, model: str, message: str) -> str:

        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": message}
            ],
            "stream": False
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(OLLAMA_URL, json=payload)
            response.raise_for_status()

            result = response.json()
            return result["message"]["content"]