import os
import logging
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import chat
from backend.agent.core import Agent
from backend.agent.skills.registry import SkillRegistry
from backend.services.scheduler import Scheduler
from backend.models import init_llm_client, is_llm_available

# Create logs directory
logs_dir = Path(__file__).parent.parent / "logs"
logs_dir.mkdir(exist_ok=True)

# Log file with timestamp
log_file = logs_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

# Configure logging with more detailed format
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(log_file, encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)
logger.info(f"Log file: {log_file}")

# Initialize LLM Client
llm_initialized = init_llm_client()
if not llm_initialized:
    logger.warning("[Config] LLM client not initialized. Set ANTHROPIC_API_KEY environment variable.")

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
    logger.info("[App] Application started")

@app.on_event("shutdown")
async def shutdown():
    scheduler.stop()
    logger.info("[App] Application stopped")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/config")
def get_config():
    """获取当前配置状态"""
    return {
        "llm_available": is_llm_available(),
        "model": os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
        "has_api_key": bool(os.getenv("ANTHROPIC_API_KEY"))
    }
