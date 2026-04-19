import logging
from typing import TYPE_CHECKING
from .planning import Intent, Plan, PlanGenerator
from .memory import Memory

if TYPE_CHECKING:
    from .skills.registry import SkillRegistry

logger = logging.getLogger(__name__)


class Agent:
    def __init__(self, skill_registry: "SkillRegistry"):
        logger.info("[Agent] Initializing Agent")
        self.skill_registry = skill_registry
        self.memory = Memory()
        self.plan_generator = PlanGenerator()
        self.pending_plan: Plan | None = None
        self.pending_intent: Intent | None = None
        logger.info("[Agent] Agent initialized successfully")

    async def process(self, user_input: str) -> dict:
        logger.info(f"[Agent] Received message: {user_input}")

        # 1. Check if there's a pending plan
        if self.pending_plan is not None:
            pending_desc = "\n".join([f"{i+1}. {s}" for i, s in enumerate(self.pending_plan.steps)])
            action = self.plan_generator.check_confirm_cancel(
                user_input=user_input,
                has_pending_plan=True,
                pending_plan_description=pending_desc
            )
            logger.info(f"[Agent] Confirm/cancel check result: {action}")

            if action == "execute":
                return await self._execute_plan(self.pending_plan)
            elif action == "cancel":
                self.pending_plan = None
                return {"type": "cancelled", "message": "已取消计划"}

        # 2. Check for matching Skill
        registered_skills = [s.name for s in self.skill_registry.list_skills()]
        if registered_skills:
            skill_match = self.plan_generator.match_skill(user_input, registered_skills)
            if skill_match.matched:
                logger.info(f"[Agent] Skill matched: {skill_match.skill_name}, reason: {skill_match.reason}")
                return {"type": "skill", "skill": skill_match.skill_name, "message": f"将执行 {skill_match.skill_name}"}

        # 3. Recognize intent
        intent = self.plan_generator.recognize_intent(user_input)
        logger.info(f"[Agent] Intent recognized: type={intent.type}, keyword={intent.keyword}, reason={intent.reason}")

        if intent.type == "unknown":
            logger.warning("[Agent] Could not recognize intent")
            return {
                "type": "unknown",
                "message": "抱歉，我无法理解你的需求。请尝试描述你想要的：\n- 分析某个话题的趋势\n- 生成技术博客\n- 管理关键词"
            }

        # 4. Generate plan
        plan = self.plan_generator.generate_plan(intent)

        # Model output logging
        model_output = {
            "intent_type": intent.type,
            "intent_keyword": intent.keyword,
            "plan_steps": plan.steps,
            "estimated_time": plan.estimated_time,
            "notes": plan.notes
        }
        logger.info(f"[Model Output] {model_output}")

        self.pending_plan = plan
        self.pending_intent = intent
        logger.info(f"[Agent] Plan generated: {len(plan.steps)} steps")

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
        """执行计划"""
        logger.info(f"[Agent] Executing plan with {len(plan.steps)} steps")
        self.pending_plan = None
        self.pending_intent = None

        # TODO: 实际执行计划的各个步骤
        logger.info("[Agent] Plan execution completed")
        return {
            "type": "executed",
            "message": "计划执行完成（详细实现待后续任务）",
            "executed_steps": plan.steps
        }
