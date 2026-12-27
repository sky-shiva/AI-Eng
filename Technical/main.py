
from uuid import uuid4

from fastapi import FastAPI, HTTPException

from Technical.schema import Chat
from Technical.database.db import save_messages, get_messages

from Technical.providers.ollama import OllamaProvider
from Technical.providers.gemini import GeminiProvider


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

    # 1. Generate or reuse conversation ID
    conversation_id = request.conversation_id or f"conv_{uuid4().hex}"

    # 2. Check provider
    if request.provider not in providers:
        raise HTTPException(
            status_code=400,
            detail="Unsupported provider"
        )

    try:
        # 3. Retrieve previous conversation history
        history = get_messages(conversation_id)

        # 4. Add current user message to history
        messages = [
            {"role": role, "content": content}
            for role, content in history
        ]

        messages.append({
            "role": "user",
            "content": request.message
        })

        # 5. Save user message
        save_messages(
            conversation_id,
            "user",
            request.message
        )

        # 6. Call selected LLM provider
        provider = providers[request.provider]

        answer = await provider.generate_response(
            model=request.model,
            messages=messages
        )

        # 7. Save assistant response
        save_messages(
            conversation_id,
            "assistant",
            answer
        )

        # 8. Return response
        return {
            "status": "success",
            "conversation_id": conversation_id,
            "provider": request.provider,
            "model": request.model,
            "response": answer
        }

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"LLM provider error: {str(e)}"
        )
