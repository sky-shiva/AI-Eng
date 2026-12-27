import os
import httpx
from dotenv import load_dotenv
from Technical.providers.base import BaseProvider

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiProvider(BaseProvider):

    async def generate_response(
        self,
        model: str,
        messages: list[dict[str, str]]
    ) -> str:

        if not GEMINI_API_KEY:
            raise RuntimeError("Gemini API key is not configured")

        url = f"{GEMINI_URL}/{model}:generateContent"

        headers = {
            "x-goog-api-key": GEMINI_API_KEY,
            "Content-Type": "application/json"
        }

        contents = []

        for msg in messages:
            role = "model" if msg["role"] == "assistant" else "user"

            contents.append({
                "role": role,
                "parts": [
                    {"text": msg["content"]}
                ]
            })

        payload = {
            "contents": contents
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                url,
                headers=headers,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            return result["candidates"][0]["content"]["parts"][0]["text"]
