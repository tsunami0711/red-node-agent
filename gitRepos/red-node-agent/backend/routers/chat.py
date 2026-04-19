import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal

logger = logging.getLogger(__name__)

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
    logger.info(f"[Chat API] POST /api/chat - message: {request.message[:50]}...")
    if agent is None:
        logger.error("[Chat API] Agent not initialized")
        raise HTTPException(status_code=500, detail="Agent not initialized")

    try:
        result = await agent.process(request.message)
        logger.info(f"[Chat API] Response type: {result.get('type')}")
        return ChatResponse(**result)
    except Exception as e:
        logger.exception(f"[Chat API] Error processing message: {e}")
        raise

@router.get("/history")
async def get_history():
    logger.info("[Chat API] GET /api/chat/history")
    if agent is None:
        logger.error("[Chat API] Agent not initialized")
        raise HTTPException(status_code=500, detail="Agent not initialized")

    return {"history": agent.memory.get_history()}

@router.delete("/history")
async def clear_history():
    logger.info("[Chat API] DELETE /api/chat/history")
    if agent is None:
        logger.error("[Chat API] Agent not initialized")
        raise HTTPException(status_code=500, detail="Agent not initialized")

    agent.memory.history_storage.save([])
    return {"message": "History cleared"}
