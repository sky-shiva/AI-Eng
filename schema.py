# chat schema
from pydantic import BaseModel

class Chat(BaseModel):
    message:str
    model:str

