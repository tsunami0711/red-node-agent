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