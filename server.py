from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
from Core.brain import Brain

app = FastAPI(title="Nezuko AI API")

# Enable CORS for the frontend to hit the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

AI_NAME = "Nezuko"
MODEL_NAME = "llama3:8b-instruct-q4_K_M"
brain = Brain(MODEL_NAME, AI_NAME)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    # Run in thread to not block the async event loop since brain.ask is synchronous
    reply = await asyncio.to_thread(brain.ask, request.message)
    return ChatResponse(reply=reply)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
