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
        self.pending_plan = None
        return {
            "type": "executed",
            "message": "计划执行完成（详细实现待后续任务）"
        }