import logging
import re
import json
from dataclasses import dataclass, field
from typing import Literal

from backend.models import Message, get_llm_client, is_llm_available

logger = logging.getLogger(__name__)

IntentType = Literal["tech_blog", "hot_topics", "keyword_management", "unknown"]


# ============ Prompt 模板 ============

INTENT_RECOGNITION_PROMPT = """你是一个意图识别助手。用户输入中文时，你需要识别其意图。

可选意图类型：
1. tech_blog - 用户想要分析某个话题并生成技术博客
2. hot_topics - 用户想要追踪热点话题、趋势分析
3. keyword_management - 用户想要管理关键词（添加、删除、查看）
4. unknown - 无法识别意图

请以 JSON 格式返回结果，包含以下字段：
- type: 意图类型
- keyword: 如果是 tech_blog，从用户输入中提取关键词（没有则返回 null）
- reason: 识别理由

直接返回 JSON，不要有其他内容。"""

PLAN_GENERATION_PROMPT = """你是一个执行计划生成助手。根据用户意图，生成详细的执行计划。

请以 JSON 格式返回，包含以下字段：
- steps: 执行步骤列表（每步一句话描述）
- estimated_time: 预估时间（如 "2-3 分钟"）
- notes: 额外的说明或建议

直接返回 JSON，不要有其他内容。"""

SKILL_MATCH_PROMPT = """你是一个 Skill 匹配助手。判断用户输入是否想要执行某个特定的 Skill。

已注册的 Skills：
{skills}

如果用户输入匹配某个 Skill，返回 JSON：
- matched: true/false
- skill_name: 匹配的 Skill 名称（如果不匹配则为空）
- reason: 匹配理由

直接返回 JSON，不要有其他内容。"""

CONFIRM_CANCEL_PROMPT = """用户发送了 "{user_input}"。

当前状态：
- 有待执行的计划: {has_pending_plan}
- 待执行计划内容: {pending_plan_description}

请判断用户的意图：
1. 如果用户确认执行计划，返回 {{"action": "execute", "reason": "理由"}}
2. 如果用户想要取消计划，返回 {{"action": "cancel", "reason": "理由"}}
3. 如果不是确认或取消，返回 {{"action": "continue", "reason": "理由"}}

直接返回 JSON，不要有其他内容。"""


# ============ 数据类 ============

@dataclass
class Intent:
    type: IntentType
    keyword: str | None = None
    raw_input: str = ""
    reason: str = ""


@dataclass
class Plan:
    steps: list[str] = field(default_factory=list)
    estimated_time: str = ""
    notes: str = ""


@dataclass
class SkillMatch:
    matched: bool
    skill_name: str = ""
    reason: str = ""


# ============ PlanGenerator ============

class PlanGenerator:
    def __init__(self):
        self._llm_available = is_llm_available()
        if self._llm_available:
            try:
                self.llm = get_llm_client()
                logger.info("[PlanGenerator] LLM client available")
            except Exception as e:
                logger.warning(f"[PlanGenerator] LLM client init failed: {e}")
                self._llm_available = False
        else:
            logger.warning("[PlanGenerator] LLM not available, will use fallback")

    def recognize_intent(self, user_input: str) -> Intent:
        """识别用户意图"""
        logger.info(f"[PlanGenerator] Recognizing intent: {user_input[:50]}...")

        if self._llm_available:
            return self._recognize_intent_with_llm(user_input)
        return self._fallback_recognize_intent(user_input)

    def _recognize_intent_with_llm(self, user_input: str) -> Intent:
        """使用 LLM 识别意图"""
        try:
            messages = [Message(role="user", content=user_input)]
            response = self.llm.chat_with_system(
                system_prompt=INTENT_RECOGNITION_PROMPT,
                messages=messages,
                temperature=0.3
            )
            logger.debug(f"[PlanGenerator] LLM response: {response}")

            result = json.loads(response)
            intent_type = result.get("type", "unknown")
            if intent_type not in ["tech_blog", "hot_topics", "keyword_management"]:
                intent_type = "unknown"

            return Intent(
                type=intent_type,
                keyword=result.get("keyword"),
                raw_input=user_input,
                reason=result.get("reason", "")
            )
        except json.JSONDecodeError as e:
            logger.error(f"[PlanGenerator] Parse LLM response failed: {e}")
            return self._fallback_recognize_intent(user_input)
        except Exception as e:
            logger.exception(f"[PlanGenerator] LLM error: {e}")
            return self._fallback_recognize_intent(user_input)

    def _fallback_recognize_intent(self, user_input: str) -> Intent:
        """基于规则的意图识别（降级方案）"""
        user_lower = user_input.lower()

        if any(kw in user_lower for kw in ["分析", "技术", "博客", "生成"]):
            keyword = self._extract_keyword(user_input)
            return Intent(type="tech_blog", keyword=keyword, raw_input=user_input, reason="规则匹配")

        if any(kw in user_lower for kw in ["热点", "热门", "趋势", "话题"]):
            return Intent(type="hot_topics", raw_input=user_input, reason="规则匹配")

        if any(kw in user_lower for kw in ["关键词", "添加", "删除", "管理"]):
            return Intent(type="keyword_management", raw_input=user_input, reason="规则匹配")

        return Intent(type="unknown", raw_input=user_input, reason="无法识别")

    def generate_plan(self, intent: Intent) -> Plan:
        """生成执行计划"""
        logger.info(f"[PlanGenerator] Generating plan for intent: {intent.type}")

        if self._llm_available:
            return self._generate_plan_with_llm(intent)
        return self._fallback_generate_plan(intent)

    def _generate_plan_with_llm(self, intent: Intent) -> Plan:
        """使用 LLM 生成计划"""
        intent_descriptions = {
            "tech_blog": f"分析主题「{intent.keyword}」并生成技术博客",
            "hot_topics": "追踪小红书热点话题",
            "keyword_management": "管理关键词",
            "unknown": "未知意图"
        }

        try:
            messages = [Message(role="user", content=f"用户意图：{intent_descriptions.get(intent.type, '未知')}\n\n请生成执行计划。")]
            response = self.llm.chat_with_system(
                system_prompt=PLAN_GENERATION_PROMPT,
                messages=messages,
                temperature=0.5
            )
            logger.debug(f"[PlanGenerator] LLM response: {response}")

            result = json.loads(response)
            return Plan(
                steps=result.get("steps", []),
                estimated_time=result.get("estimated_time", "1-2 分钟"),
                notes=result.get("notes", "")
            )
        except json.JSONDecodeError as e:
            logger.error(f"[PlanGenerator] Parse plan failed: {e}")
            return self._fallback_generate_plan(intent)
        except Exception as e:
            logger.exception(f"[PlanGenerator] LLM error: {e}")
            return self._fallback_generate_plan(intent)

    def _fallback_generate_plan(self, intent: Intent) -> Plan:
        """基于规则的计划生成（降级方案）"""
        if intent.type == "tech_blog":
            return Plan(
                steps=[
                    f"搜索小红书「{intent.keyword}」相关内容" if intent.keyword else "搜索小红书相关内容",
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

    def match_skill(self, user_input: str, registered_skills: list[str]) -> SkillMatch:
        """匹配 Skill"""
        if not registered_skills:
            return SkillMatch(matched=False)

        logger.info(f"[PlanGenerator] Matching skill: {user_input[:50]}...")

        if self._llm_available:
            return self._match_skill_with_llm(user_input, registered_skills)
        return SkillMatch(matched=False, reason="LLM 不可用")

    def _match_skill_with_llm(self, user_input: str, registered_skills: list[str]) -> SkillMatch:
        """使用 LLM 匹配 Skill"""
        skills_text = "\n".join([f"- {s}" for s in registered_skills])

        try:
            messages = [Message(role="user", content=user_input)]
            response = self.llm.chat_with_system(
                system_prompt=SKILL_MATCH_PROMPT.format(skills=skills_text),
                messages=messages,
                temperature=0.3
            )
            logger.debug(f"[PlanGenerator] Skill match response: {response}")

            result = json.loads(response)
            return SkillMatch(
                matched=result.get("matched", False),
                skill_name=result.get("skill_name", ""),
                reason=result.get("reason", "")
            )
        except Exception as e:
            logger.exception(f"[PlanGenerator] Skill match error: {e}")
            return SkillMatch(matched=False, reason=f"匹配失败: {e}")

    def check_confirm_cancel(
        self,
        user_input: str,
        has_pending_plan: bool,
        pending_plan_description: str = ""
    ) -> Literal["execute", "cancel", "continue"]:
        """判断用户是确认还是取消计划"""
        logger.info(f"[PlanGenerator] Checking confirm/cancel: {user_input}")

        if self._llm_available:
            return self._check_confirm_cancel_with_llm(user_input, has_pending_plan, pending_plan_description)
        return self._fallback_check_confirm_cancel(user_input)

    def _check_confirm_cancel_with_llm(
        self,
        user_input: str,
        has_pending_plan: bool,
        pending_plan_description: str
    ) -> Literal["execute", "cancel", "continue"]:
        """使用 LLM 判断确认/取消"""
        try:
            messages = [Message(role="user", content=user_input)]
            response = self.llm.chat_with_system(
                system_prompt=CONFIRM_CANCEL_PROMPT.format(
                    user_input=user_input,
                    has_pending_plan="是" if has_pending_plan else "否",
                    pending_plan_description=pending_plan_description or "无"
                ),
                messages=messages,
                temperature=0.3
            )
            logger.debug(f"[PlanGenerator] Confirm/cancel response: {response}")

            result = json.loads(response)
            action = result.get("action", "continue")
            if action not in ["execute", "cancel"]:
                action = "continue"
            return action
        except Exception as e:
            logger.exception(f"[PlanGenerator] Confirm/cancel error: {e}")
            return self._fallback_check_confirm_cancel(user_input)

    def _fallback_check_confirm_cancel(self, user_input: str) -> Literal["execute", "cancel", "continue"]:
        """基于规则的确认/取消判断（降级方案）"""
        confirm_words = ["确认", "执行", "好的", "开始", "ok", "yes", "是"]
        cancel_words = ["取消", "算了", "不执行", "no", "否"]

        user_lower = user_input.lower()
        if any(w in user_lower for w in confirm_words):
            return "execute"
        if any(w in user_lower for w in cancel_words):
            return "cancel"
        return "continue"

    def _extract_keyword(self, text: str) -> str | None:
        """提取关键词"""
        matches = re.findall(r'["\"](.+?)["\"]', text)
        if matches:
            return matches[0]

        match = re.search(r'关于(.+?)[的\s]', text)
        if match:
            return match.group(1).strip()

        match = re.search(r'分析\s+(.+?)(?:\s+的|$)', text)
        if match:
            return match.group(1).strip()

        return None
