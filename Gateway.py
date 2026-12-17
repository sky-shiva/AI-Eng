from fastapi import FastAPI
from schema import Chat
app=FastAPI()

#health checking end point
@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "service":"llm-gateway"
    }

# chat end point
@app.post("/v1//chat")
def send_msg(request:Chat):
    return{
        "status":"sucess",
        "model":request.model,
        "response":f"you asked this question {request.message}"
    }
    
