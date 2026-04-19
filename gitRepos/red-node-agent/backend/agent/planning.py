import logging
from dataclasses import dataclass, field
from typing import Literal
import re

logger = logging.getLogger(__name__)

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
        user_lower = user_input.lower()
        logger.debug(f"[PlanGenerator] Recognizing intent from: {user_input[:50]}")

        # Check tech_blog first - more specific intent with analysis keywords
        if any(kw in user_lower for kw in ["分析", "技术", "博客", "生成"]):
            keyword = self._extract_keyword(user_input)
            logger.debug(f"[PlanGenerator] Detected tech_blog intent, keyword: {keyword}")
            return Intent(type="tech_blog", keyword=keyword, raw_input=user_input)

        if any(kw in user_lower for kw in ["热点", "热门", "趋势", "话题"]):
            logger.debug("[PlanGenerator] Detected hot_topics intent")
            return Intent(type="hot_topics", raw_input=user_input)

        if any(kw in user_lower for kw in ["关键词", "添加", "删除", "管理"]):
            logger.debug("[PlanGenerator] Detected keyword_management intent")
            return Intent(type="keyword_management", raw_input=user_input)

        logger.debug("[PlanGenerator] Could not recognize intent")
        return Intent(type="unknown", raw_input=user_input)

    def _extract_keyword(self, text: str) -> str | None:
        # First try quoted strings
        matches = re.findall(r'["\"](.+?)["\"]', text)
        if matches:
            return matches[0]

        # Try to extract keyword after "关于"
        match = re.search(r'关于(.+?)[的\s]', text)
        if match:
            return match.group(1).strip()

        # Try to extract keyword after "分析"
        match = re.search(r'分析\s+(.+?)(?:\s+的|$)', text)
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