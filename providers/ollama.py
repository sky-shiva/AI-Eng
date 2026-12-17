
import httpx


OLLAMA_URL = "http://localhost:11434/api/chat"


async def generate_response(model: str, message: str):

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ],
        "stream": False
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            OLLAMA_URL,
            json=payload
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]
