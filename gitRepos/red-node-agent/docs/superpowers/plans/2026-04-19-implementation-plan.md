# 小红书爆款内容分析器 - 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 实现一个 Agent 架构的小红书内容分析器，支持通过对话描述需求，生成技术博客和热点追踪报告。

**Architecture:** 规划型 Agent（用户确认计划后执行），自实现 Agent 框架（不用 LangChain），Skill 系统支持扩展。

**Tech Stack:** Python FastAPI (后端) + React 18 + Vite + shadcn/ui (前端) + JSON 文件存储

---

## 项目结构

```
project/
├── backend/
│   ├── main.py
│   ├── agent/
│   │   ├── core.py           # Agent 核心
│   │   ├── planning.py       # 规划器
│   │   ├── memory.py         # 记忆模块
│   │   └── skills/           # Skill 系统
│   │       ├── registry.py
│   │       ├── skill.py
│   │       └── implementations/
│   ├── routers/
│   │   ├── chat.py
│   │   ├── tech_blog.py
│   │   ├── hot_topics.py
│   │   └── keywords.py
│   └── services/
│       ├── collector.py
│       ├── analyzer.py
│       └── generator.py
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── hooks/
├── data/
│   ├── keywords.json
│   ├── records.json
│   └── memory/
└── output/
    ├── tech-blog/
    └── hot-topics/
```

---

## Phase 1: 项目基础

### Task 1: 初始化项目目录结构

**Files:**
- Create: `backend/__init__.py`
- Create: `backend/main.py`
- Create: `backend/agent/__init__.py`
- Create: `backend/agent/core.py`
- Create: `backend/agent/planning.py`
- Create: `backend/agent/memory.py`
- Create: `backend/agent/skills/__init__.py`
- Create: `backend/agent/skills/skill.py`
- Create: `backend/agent/skills/registry.py`
- Create: `backend/routers/__init__.py`
- Create: `backend/services/__init__.py`
- Create: `backend/models/__init__.py`
- Create: `data/keywords.json`
- Create: `data/records.json`
- Create: `data/memory/user_preferences.json`
- Create: `output/tech-blog/.gitkeep`
- Create: `output/hot-topics/.gitkeep`

- [ ] **Step 1: Create all directory structures**

```bash
mkdir -p backend/agent/skills/implementations
mkdir -p backend/routers
mkdir -p backend/services
mkdir -p backend/models
mkdir -p data/memory
mkdir -p output/tech-blog
mkdir -p output/hot-topics
touch output/tech-blog/.gitkeep
touch output/hot-topics/.gitkeep
```

- [ ] **Step 2: Create Python package init files**

```bash
touch backend/__init__.py
touch backend/agent/__init__.py
touch backend/agent/skills/__init__.py
touch backend/routers/__init__.py
touch backend/services/__init__.py
touch backend/models/__init__.py
```

- [ ] **Step 3: Create initial JSON files**

```json
// data/keywords.json
{ "keywords": [] }

// data/records.json
{ "records": [] }

// data/memory/user_preferences.json
{
  "writing_style": "",
  "preferred_length": "",
  "topics_of_interest": [],
  "feedback_history": []
}
```

- [ ] **Step 4: Create FastAPI main.py with health check**

```python
from fastapi import FastAPI

app = FastAPI(title="小红书内容分析器")

@app.get("/health")
def health():
    return {"status": "ok"}
```

- [ ] **Step 5: Add backend dependencies**

```bash
pip install fastapi uvicorn apscheduler openai
```

- [ ] **Step 6: Commit**

```bash
git add .
git commit -m "feat: initialize project structure"
```

---

### Task 2: JSON 数据存储层

**Files:**
- Create: `backend/services/storage.py`

- [ ] **Step 1: Write tests for JSON storage**

```python
import pytest
import os
import tempfile
from backend.services.storage import JSONStorage

def test_save_and_load():
    storage = JSONStorage("test_data.json")

    data = {"name": "test", "value": 123}
    storage.save(data)

    loaded = storage.load()
    assert loaded == data

def test_load_nonexistent_returns_default():
    storage = JSONStorage("nonexistent.json")
    default = {"default": True}
    loaded = storage.load(default=default)
    assert loaded == default
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest backend/services/test_storage.py -v
# Expected: FAIL - module not found
```

- [ ] **Step 3: Implement JSONStorage**

```python
import json
from pathlib import Path
from typing import Any

class JSONStorage:
    def __init__(self, relative_path: str):
        self.file_path = Path(__file__).parent.parent.parent / relative_path

    def save(self, data: Any) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, default: Any = None) -> Any:
        if not self.file_path.exists():
            return default if default is not None else {}
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest backend/services/test_storage.py -v
# Expected: PASS
```

- [ ] **Step 5: Commit**

```bash
git add backend/services/storage.py
git commit -m "feat: add JSON storage layer"
```

---

## Phase 2: Agent 核心

### Task 3: Memory 模块

**Files:**
- Create: `backend/agent/memory.py`
- Create: `backend/agent/test_memory.py`

- [ ] **Step 1: Write tests for Memory module**

```python
import pytest
from backend.agent.memory import Memory, UserPreferences

def test_save_and_load_preferences():
    memory = Memory()
    prefs = UserPreferences(
        writing_style="技术详细",
        preferred_length="2000-3000字",
        topics_of_interest=["AI", "LLM"]
    )

    memory.save_preferences(prefs)
    loaded = memory.load_preferences()

    assert loaded.writing_style == "技术详细"
    assert loaded.topics_of_interest == ["AI", "LLM"]
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest backend/agent/test_memory.py -v
# Expected: FAIL
```

- [ ] **Step 3: Implement Memory module**

```python
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from backend.services.storage import JSONStorage

@dataclass
class UserPreferences:
    writing_style: str = ""
    preferred_length: str = ""
    topics_of_interest: list = field(default_factory=list)
    feedback_history: list = field(default_factory=list)

class Memory:
    def __init__(self):
        self.prefs_storage = JSONStorage("data/memory/user_preferences.json")
        self.history_storage = JSONStorage("data/memory/session_history.json")

    def save_preferences(self, prefs: UserPreferences):
        data = {
            "writing_style": prefs.writing_style,
            "preferred_length": prefs.preferred_length,
            "topics_of_interest": prefs.topics_of_interest,
            "feedback_history": prefs.feedback_history
        }
        self.prefs_storage.save(data)

    def load_preferences(self) -> UserPreferences:
        data = self.prefs_storage.load(default={})
        return UserPreferences(
            writing_style=data.get("writing_style", ""),
            preferred_length=data.get("preferred_length", ""),
            topics_of_interest=data.get("topics_of_interest", []),
            feedback_history=data.get("feedback_history", [])
        )

    def add_to_history(self, role: str, content: str):
        history = self.history_storage.load(default=[])
        history.append({"role": role, "content": content, "timestamp": datetime.now().isoformat()})
        self.history_storage.save(history)

    def get_history(self, limit: int = 50) -> list:
        return self.history_storage.load(default=[])[-limit:]
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest backend/agent/test_memory.py -v
# Expected: PASS
```

- [ ] **Step 5: Commit**

```bash
git add backend/agent/memory.py backend/agent/test_memory.py
git commit -m "feat: add Memory module for user preferences"
```

---

### Task 4: Skill 系统

**Files:**
- Create: `backend/agent/skills/skill.py`
- Create: `backend/agent/skills/registry.py`
- Create: `backend/agent/skills/test_registry.py`

- [ ] **Step 1: Write tests for SkillRegistry**

```python
import pytest
from backend.agent.skills.skill import Skill, SkillResult
from backend.agent.skills.registry import SkillRegistry

def test_register_and_find_skill():
    registry = SkillRegistry()

    def dummy_execute(**kwargs):
        return SkillResult(success=True, data="ok", skill_name="test")

    skill = Skill(
        name="test_skill",
        description="Test skill",
        triggers=["test", "dummy"],
        execute=dummy_execute
    )

    registry.register(skill)
    found = registry.find_skill("run test")

    assert found is not None
    assert found.name == "test_skill"

def test_find_skill_returns_none_for_unknown():
    registry = SkillRegistry()
    found = registry.find_skill("completely unknown intent")
    assert found is None
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest backend/agent/skills/test_registry.py -v
# Expected: FAIL
```

- [ ] **Step 3: Implement Skill base class**

```python
from dataclasses import dataclass
from typing import Any, Callable

@dataclass
class Skill:
    name: str
    description: str
    triggers: list[str]
    execute: Callable[..., Any]
    parameters: dict | None = None

@dataclass
class SkillResult:
    success: bool
    data: Any = None
    error: str | None = None
    skill_name: str = ""
```

- [ ] **Step 4: Implement SkillRegistry**

```python
class SkillRegistry:
    def __init__(self):
        self._skills: dict[str, Skill] = {}

    def register(self, skill: Skill):
        self._skills[skill.name] = skill

    def unregister(self, name: str):
        self._skills.pop(name, None)

    def find_skill(self, intent: str) -> Skill | None:
        intent_lower = intent.lower()
        for skill in self._skills.values():
            if any(trigger.lower() in intent_lower for trigger in skill.triggers):
                return skill
        return None

    def list_skills(self) -> list[Skill]:
        return list(self._skills.values())
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
pytest backend/agent/skills/test_registry.py -v
# Expected: PASS
```

- [ ] **Step 6: Commit**

```bash
git add backend/agent/skills/
git commit -m "feat: add Skill system base (Skill class + Registry)"
```

---

### Task 5: Agent Core + Planning

**Files:**
- Create: `backend/agent/planning.py`
- Create: `backend/agent/core.py`
- Create: `backend/agent/test_agent.py`

- [ ] **Step 1: Write tests for Intent recognition and Plan generation**

```python
import pytest
from backend.agent.planning import Intent, Plan, PlanGenerator

def test_recognize_tech_blog_intent():
    generator = PlanGenerator()

    intent = generator.recognize_intent("帮我分析 AI Agent 的趋势")
    assert intent.type == "tech_blog"
    assert intent.keyword == "AI Agent"

def test_recognize_hot_topics_intent():
    generator = PlanGenerator()

    intent = generator.recognize_intent("最近有什么热点话题")
    assert intent.type == "hot_topics"

def test_generate_plan_for_tech_blog():
    generator = PlanGenerator()
    intent = Intent(type="tech_blog", keyword="RAG", raw_input="分析 RAG 技术")

    plan = generator.generate_plan(intent)

    assert len(plan.steps) > 0
    assert any("搜索" in step for step in plan.steps)
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest backend/agent/test_agent.py -v
# Expected: FAIL
```

- [ ] **Step 3: Implement Intent and Plan classes**

```python
from dataclasses import dataclass, field
from typing import Literal

IntentType = Literal["tech_blog", "hot_topics", "keyword_management", "unknown"]

@dataclass
class Intent:
    type: IntentType
    keyword: str | None = None
    raw_input: str = ""

@dataclass
class Plan:
    steps: list[str] = field(default_factory=list)
    estimated_time: str = ""
    notes: str = ""

@dataclass
class PlanGenerator:
    def recognize_intent(self, user_input: str) -> Intent:
        # Simple keyword-based intent recognition
        user_lower = user_input.lower()

        if any(kw in user_lower for kw in ["热点", "热门", "趋势", "话题"]):
            return Intent(type="hot_topics", raw_input=user_input)

        if any(kw in user_lower for kw in ["关键词", "添加", "删除", "管理"]):
            return Intent(type="keyword_management", raw_input=user_input)

        if any(kw in user_lower for kw in ["分析", "技术", "博客", "生成"]):
            # Extract keyword if present
            keyword = self._extract_keyword(user_input)
            return Intent(type="tech_blog", keyword=keyword, raw_input=user_input)

        return Intent(type="unknown", raw_input=user_input)

    def _extract_keyword(self, text: str) -> str | None:
        # Simple keyword extraction - look for quoted terms or topic words
        import re
        matches = re.findall(r'["\"](.+?)["\"]', text)
        if matches:
            return matches[0]
        # Look for patterns like "关于 X" or "X 技术"
        match = re.search(r'关于(.+?)[的\s]', text)
        if match:
            return match.group(1).strip()
        return None

    def generate_plan(self, intent: Intent) -> Plan:
        if intent.type == "tech_blog":
            return Plan(
                steps=[
                    f"搜索小红书 \"{intent.keyword}\" 相关内容" if intent.keyword else "搜索小红书相关内容",
                    "获取 Top 20 爆款笔记",
                    "分析内容趋势、技术栈、热门话题",
                    "生成技术博客 HTML",
                    "保存到 output/tech-blog/"
                ],
                estimated_time="2-3 分钟",
                notes="根据你的偏好，我会生成详细的技术分析报告"
            )

        if intent.type == "hot_topics":
            return Plan(
                steps=[
                    "获取小红书平台热门内容",
                    "获取 Top 20 热点话题",
                    "分析评论区情感和热搜原因",
                    "生成热点追踪报告 HTML",
                    "保存到 output/hot-topics/"
                ],
                estimated_time="3-5 分钟",
                notes="报告会包含情感分析和趋势预测"
            )

        return Plan(steps=[], notes="无法理解你的需求，请尝试更明确的描述")
```

- [ ] **Step 4: Implement Agent Core**

```python
from typing import TYPE_CHECKING
from .planning import Intent, Plan, PlanGenerator
from .memory import Memory

if TYPE_CHECKING:
    from .skills.registry import SkillRegistry

class Agent:
    def __init__(self, skill_registry: "SkillRegistry"):
        self.skill_registry = skill_registry
        self.memory = Memory()
        self.plan_generator = PlanGenerator()
        self.pending_plan: Plan | None = None
        self.pending_intent: Intent | None = None

    async def process(self, user_input: str) -> dict:
        # 1. Check if there's a pending plan to execute
        if self.pending_plan is not None:
            return await self._execute_plan(self.pending_plan)

        # 2. Check if user is confirming/canceling plan
        if user_input.lower() in ["确认", "执行", "好的", "开始"]:
            if self.pending_plan:
                return await self._execute_plan(self.pending_plan)

        if user_input.lower() in ["取消", "算了"]:
            self.pending_plan = None
            return {"type": "cancelled", "message": "已取消计划"}

        # 3. Check for matching Skill
        skill = self.skill_registry.find_skill(user_input)
        if skill:
            return {"type": "skill", "skill": skill.name, "message": f"将执行 {skill.name}"}

        # 4. Recognize intent and generate plan
        intent = self.plan_generator.recognize_intent(user_input)

        if intent.type == "unknown":
            return {"type": "unknown", "message": "抱歉，我无法理解你的需求。请尝试描述你想要的：\n- 分析某个话题的趋势\n- 生成技术博客\n- 管理关键词"}

        # 5. Generate plan and ask for confirmation
        plan = self.plan_generator.generate_plan(intent)
        self.pending_plan = plan
        self.pending_intent = intent

        return {
            "type": "plan",
            "intent": {"type": intent.type, "keyword": intent.keyword},
            "plan": {
                "steps": plan.steps,
                "estimated_time": plan.estimated_time,
                "notes": plan.notes
            },
            "message": "我制定了一个计划，请确认是否执行"
        }

    async def _execute_plan(self, plan: Plan) -> dict:
        # Placeholder - actual execution will be implemented in tools
        self.pending_plan = None
        return {
            "type": "executed",
            "message": "计划执行完成（详细实现待后续任务）"
        }
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
pytest backend/agent/test_agent.py -v
# Expected: PASS
```

- [ ] **Step 6: Commit**

```bash
git add backend/agent/planning.py backend/agent/core.py backend/agent/test_agent.py
git commit -m "feat: add Agent core with intent recognition and plan generation"
```

---

## Phase 3: 后端 API

### Task 6: Chat API 路由

**Files:**
- Create: `backend/routers/chat.py`
- Create: `backend/routers/test_chat.py`

- [ ] **Step 1: Write tests for Chat API**

```python
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_chat_endpoint_exists():
    response = client.post("/api/chat", json={"message": "你好"})
    assert response.status_code == 200

def test_chat_returns_plan():
    response = client.post("/api/chat", json={"message": "分析 AI Agent 趋势"})
    data = response.json()
    assert data["type"] == "plan"
    assert "steps" in data["plan"]
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest backend/routers/test_chat.py -v
# Expected: FAIL - endpoint not found
```

- [ ] **Step 3: Implement Chat router**

```python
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
```

- [ ] **Step 4: Update main.py to include routers**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import chat, tech_blog, hot_topics, keywords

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

@app.get("/health")
def health():
    return {"status": "ok"}
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
pytest backend/routers/test_chat.py -v
# Expected: PASS
```

- [ ] **Step 6: Commit**

```bash
git add backend/routers/chat.py backend/routers/test_chat.py backend/main.py
git commit -m "feat: add Chat API router"
```

---

## Phase 4: 前端基础

### Task 7: 初始化 React 项目

**Files:**
- Create: `frontend/` (Vite + React project)

- [ ] **Step 1: Create Vite React project**

```bash
cd frontend
npm create vite@latest . -- --template react-ts
npm install
```

- [ ] **Step 2: Install dependencies**

```bash
npm install react-router-dom @radix-ui/themes axum
```

- [ ] **Step 3: Verify dev server works**

```bash
npm run dev
# Expected: Server running on http://localhost:5173
```

- [ ] **Step 4: Commit**

```bash
git add frontend/
git commit -m "feat: initialize React frontend with Vite"
```

---

### Task 8: 配置 shadcn/ui

**Files:**
- Modify: `frontend/package.json`
- Create: `frontend/components.json`

- [ ] **Step 1: Initialize shadcn/ui**

```bash
cd frontend
npx shadcn@latest init
# Select defaults, use Tailwind CSS
```

- [ ] **Step 2: Add required components**

```bash
npx shadcn@latest add button card input textarea sidebar dialog table
```

- [ ] **Step 3: Commit**

```bash
git add frontend/
git commit -m "feat: configure shadcn/ui components"
```

---

### Task 9: Chat 页面

**Files:**
- Create: `frontend/src/pages/Chat.tsx`
- Create: `frontend/src/components/ChatMessage.tsx`
- Create: `frontend/src/components/PlanPreview.tsx`
- Modify: `frontend/src/App.tsx`

- [ ] **Step 1: Write ChatMessage component**

```tsx
import { Card } from "@/components/ui/card"

interface ChatMessageProps {
  role: "user" | "assistant"
  content: string
}

export function ChatMessage({ role, content }: ChatMessageProps) {
  return (
    <Card className={`p-4 ${role === "user" ? "bg-primary text-primary-foreground" : "bg-muted"}`}>
      <p className="whitespace-pre-wrap">{content}</p>
    </Card>
  )
}
```

- [ ] **Step 2: Write PlanPreview component**

```tsx
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"

interface PlanPreviewProps {
  steps: string[]
  estimatedTime: string
  notes: string
  onConfirm: () => void
  onCancel: () => void
}

export function PlanPreview({ steps, estimatedTime, notes, onConfirm, onCancel }: PlanPreviewProps) {
  return (
    <Card className="p-4 space-y-4">
      <div className="flex justify-between items-center">
        <h3 className="font-bold">📋 执行计划</h3>
        <span className="text-sm text-muted-foreground">预计 {estimatedTime}</span>
      </div>

      <ol className="list-decimal list-inside space-y-1">
        {steps.map((step, i) => (
          <li key={i}>{step}</li>
        ))}
      </ol>

      {notes && (
        <p className="text-sm text-muted-foreground italic">💡 {notes}</p>
      )}

      <div className="flex gap-2">
        <Button onClick={onConfirm}>确认执行</Button>
        <Button variant="outline" onClick={onCancel}>取消</Button>
      </div>
    </Card>
  )
}
```

- [ ] **Step 3: Write Chat page**

```tsx
import { useState } from "react"
import { ChatMessage } from "@/components/ChatMessage"
import { PlanPreview } from "@/components/PlanPreview"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"

interface Message {
  role: "user" | "assistant"
  content: string
}

interface Plan {
  steps: string[]
  estimated_time: string
  notes: string
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "你好！我是小红书内容分析助手。告诉我你想做什么：\n• 搜索并分析特定话题的爆款内容\n• 生成技术博客\n• 追踪热点话题\n• 管理关键词" }
  ])
  const [input, setInput] = useState("")
  const [pendingPlan, setPendingPlan] = useState<Plan | null>(null)
  const [loading, setLoading] = useState(false)

  const sendMessage = async () => {
    if (!input.trim()) return

    setLoading(true)
    setMessages(prev => [...prev, { role: "user", content: input }])

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: input })
      })

      const data = await response.json()

      if (data.type === "plan") {
        setPendingPlan(data.plan)
        setMessages(prev => [...prev, {
          role: "assistant",
          content: `${data.message}\n\n我将执行以下计划：\n${data.plan.steps.map((s: string, i: number) => `${i+1}. ${s}`).join('\n')}`
        }])
      } else {
        setMessages(prev => [...prev, {
          role: "assistant",
          content: data.message
        }])
      }
    } catch (error) {
      setMessages(prev => [...prev, {
        role: "assistant",
        content: "抱歉，发生了错误。请稍后重试。"
      }])
    }

    setLoading(false)
    setInput("")
  }

  const confirmPlan = () => {
    if (pendingPlan) {
      sendMessage() // This would need to track plan confirmation state
    }
  }

  return (
    <div className="flex flex-col h-screen p-4 max-w-3xl mx-auto">
      <div className="flex-1 overflow-y-auto space-y-4 mb-4">
        {messages.map((msg, i) => (
          <ChatMessage key={i} role={msg.role} content={msg.content} />
        ))}

        {pendingPlan && (
          <PlanPreview
            steps={pendingPlan.steps}
            estimatedTime={pendingPlan.estimated_time}
            notes={pendingPlan.notes}
            onConfirm={() => setPendingPlan(null)}
            onCancel={() => setPendingPlan(null)}
          />
        )}
      </div>

      <div className="flex gap-2">
        <Textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="输入你的需求..."
          onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
        />
        <Button onClick={sendMessage} disabled={loading}>
          {loading ? "..." : "发送"}
        </Button>
      </div>
    </div>
  )
}
```

- [ ] **Step 4: Update App.tsx with routing**

```tsx
import { BrowserRouter, Routes, Route } from "react-router-dom"
import Chat from "./pages/Chat"

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Chat />} />
      </Routes>
    </BrowserRouter>
  )
}
```

- [ ] **Step 5: Test in browser**

```bash
npm run dev
# Verify: http://localhost:5173 shows chat interface
```

- [ ] **Step 6: Commit**

```bash
git add frontend/src/pages/Chat.tsx frontend/src/components/
git commit -m "feat: add Chat page with message display and plan preview"
```

---

## Phase 5: 管理后台

### Task 10: 侧边栏和布局

**Files:**
- Create: `frontend/src/components/Sidebar.tsx`
- Create: `frontend/src/components/Layout.tsx`
- Modify: `frontend/src/App.tsx`

- [ ] **Step 1: Write Sidebar component**

```tsx
import { Link, useLocation } from "react-router-dom"
import { Card } from "@/components/ui/card"

const navItems = [
  { path: "/", label: "对话", icon: "💬" },
  { path: "/dashboard", label: "管理后台", icon: "📊" },
  { path: "/tech-blog", label: "技术博客", icon: "📝" },
  { path: "/hot-topics", label: "热点话题", icon: "🔥" },
  { path: "/keywords", label: "关键词管理", icon: "🔑" },
]

export function Sidebar() {
  const location = useLocation()

  return (
    <Card className="w-64 h-screen p-4">
      <h1 className="text-xl font-bold mb-6">📕 小红书分析器</h1>
      <nav className="space-y-2">
        {navItems.map(item => (
          <Link
            key={item.path}
            to={item.path}
            className={`flex items-center gap-2 p-2 rounded hover:bg-muted ${
              location.pathname === item.path ? "bg-muted" : ""
            }`}
          >
            <span>{item.icon}</span>
            <span>{item.label}</span>
          </Link>
        ))}
      </nav>
    </Card>
  )
}
```

- [ ] **Step 2: Write Layout component**

```tsx
import { Outlet } from "react-router-dom"
import { Sidebar } from "./Sidebar"

export function Layout() {
  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 p-6">
        <Outlet />
      </main>
    </div>
  )
}
```

- [ ] **Step 3: Update App.tsx with layout**

```tsx
import { BrowserRouter, Routes, Route } from "react-router-dom"
import { Layout } from "@/components/Layout"
import Chat from "./pages/Chat"
import Dashboard from "./pages/Dashboard"

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Chat />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/tech-blog" element={<div>技术博客列表</div>} />
          <Route path="/hot-topics" element={<div>热点话题列表</div>} />
          <Route path="/keywords" element={<div>关键词管理</div>} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components/Sidebar.tsx frontend/src/components/Layout.tsx
git commit -m "feat: add Sidebar and Layout components"
```

---

## Phase 6: 定时任务和生成工具

### Task 11: 定时任务集成

**Files:**
- Create: `backend/services/scheduler.py`
- Modify: `backend/main.py`

- [ ] **Step 1: Write scheduler service**

```python
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

class Scheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()

    def start(self):
        # 每天 22:00 执行
        self.scheduler.add_job(
            self._daily_generation,
            CronTrigger(hour=22, minute=0),
            id="daily_generation"
        )
        self.scheduler.start()
        logger.info("Scheduler started - daily generation at 22:00")

    def stop(self):
        self.scheduler.shutdown()

    async def _daily_generation(self):
        # This will trigger the generation process
        # Implementation in later tasks
        logger.info("Daily generation triggered")
```

- [ ] **Step 2: Integrate into main.py**

```python
from backend.services.scheduler import Scheduler

scheduler = Scheduler()

@app.on_event("startup")
async def startup():
    scheduler.start()

@app.on_event("shutdown")
async def shutdown():
    scheduler.stop()
```

- [ ] **Step 3: Commit**

```bash
git add backend/services/scheduler.py backend/main.py
git commit -m "feat: add APScheduler for daily 22:00 generation"
```

---

## 实施顺序建议

| 阶段 | 任务 | 说明 |
|------|------|------|
| **Phase 1** | Task 1-2 | 项目初始化 + 存储层 |
| **Phase 2** | Task 3-5 | Agent 核心 (Memory, Skills, Planning) |
| **Phase 3** | Task 6 | Chat API 路由 |
| **Phase 4** | Task 7-9 | 前端初始化 + Chat 页面 |
| **Phase 5** | Task 10 | 管理后台布局 |
| **Phase 6** | Task 11 | 定时任务 |

---

## 待后续实现的内容

以下功能在 MVP 阶段不包含，将在后续迭代中实现：

1. **工具实现** - xiaohongshu-cli 集成、内容分析、HTML 生成
2. **关键词管理 API** - 增删改查
3. **内容列表 API** - 技术博客/热点话题列表
4. **Skill 实现** - HTML Style Creator 等
5. **前端详情页** - 查看生成的内容
6. **完整功能** - 计划执行、进度反馈

---

## 实施检查清单

每个任务完成后检查：

- [ ] 所有测试通过
- [ ] 代码已提交
- [ ] 功能可演示
