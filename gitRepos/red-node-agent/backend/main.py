from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import chat
from backend.agent.core import Agent
from backend.agent.skills.registry import SkillRegistry

app = FastAPI(title="小红书内容分析器")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Agent
skill_registry = SkillRegistry()
agent = Agent(skill_registry=skill_registry)
chat.set_agent(agent)

# Include routers
app.include_router(chat.router)

@app.get("/health")
def health():
    return {"status": "ok"}
