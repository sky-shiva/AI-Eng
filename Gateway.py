
from fastapi import FastAPI, HTTPException
from schema import Chat

from providers.ollama import generate_response as ollama_generate
from providers.gemini import generate_response as gemini_generate

app = FastAPI()


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "llm-gateway"
    }


@app.post("/v1/chat")
async def send_msg(request: Chat):

    if request.provider not in ["ollama", "gemini"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported provider"
        )

    try:
        if request.provider == "ollama":
            answer = await ollama_generate(
                model=request.model,
                message=request.message
            )

        elif request.provider == "gemini":
            answer = await gemini_generate(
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
