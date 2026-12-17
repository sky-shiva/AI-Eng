from pydantic import BaseModel, Field

class Chat(BaseModel):
    provider: str
    model: str
    message: str = Field(min_length=1)
    conversation_id: str | None = None