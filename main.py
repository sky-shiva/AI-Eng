
from fastapi import FastAPI, HTTPException
from schema import Chat

from providers.ollama import OllamaProvider
from providers.gemini import GeminiProvider

app = FastAPI()

# Provider registry
providers = {
    "ollama": OllamaProvider(),
    "gemini": GeminiProvider()
}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "llm-gateway"
    }


@app.post("/v1/chat")
async def send_msg(request: Chat):

    if request.provider not in providers:
        raise HTTPException(
            status_code=400,
            detail="Unsupported provider"
        )

    try:
        provider = providers[request.provider]

        answer = await provider.generate_response(
            model=request.model,
            message=request.message
        )

        return {
            "status": "success",
            "provider": request.provider,
            "model": request.model,
            "response": answer
        }

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"LLM provider error: {str(e)}"
        )
