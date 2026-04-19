import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import chat
from backend.agent.core import Agent
from backend.agent.skills.registry import SkillRegistry
from backend.services.scheduler import Scheduler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Scheduler
scheduler = Scheduler()

# Initialize Agent
skill_registry = SkillRegistry()
agent = Agent(skill_registry=skill_registry)
chat.set_agent(agent)

app = FastAPI(title="小红书内容分析器")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)

@app.on_event("startup")
async def startup():
    scheduler.start()
    logger.info("Application started")

@app.on_event("shutdown")
async def shutdown():
    scheduler.stop()
    logger.info("Application stopped")

@app.get("/health")
def health():
    return {"status": "ok"}
