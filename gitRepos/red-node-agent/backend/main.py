import logging
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import chat
from backend.agent.core import Agent
from backend.agent.skills.registry import SkillRegistry
from backend.services.scheduler import Scheduler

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
