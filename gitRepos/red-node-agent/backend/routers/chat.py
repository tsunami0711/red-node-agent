from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal

router = APIRouter(prefix="/api/chat", tags=["chat"])

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    type: Literal["plan", "skill", "executed", "cancelled", "unknown"]
    message: str
    intent: dict | None = None
    plan: dict | None = None
    skill: str | None = None

# Agent instance will be injected
agent = None

def set_agent(a):
    global agent
    agent = a

@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if agent is None:
        raise HTTPException(status_code=500, detail="Agent not initialized")

    result = await agent.process(request.message)
    return ChatResponse(**result)

@router.get("/history")
async def get_history():
    if agent is None:
        raise HTTPException(status_code=500, detail="Agent not initialized")

    return {"history": agent.memory.get_history()}

@router.delete("/history")
async def clear_history():
    if agent is None:
        raise HTTPException(status_code=500, detail="Agent not initialized")

    agent.memory.history_storage.save([])
    return {"message": "History cleared"}
