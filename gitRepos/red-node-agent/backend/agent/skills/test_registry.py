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

def test_list_skills():
    registry = SkillRegistry()

    def dummy_execute(**kwargs):
        return SkillResult(success=True, data="ok", skill_name="test")

    skill1 = Skill(name="skill1", description="Skill 1", triggers=["a"], execute=dummy_execute)
    skill2 = Skill(name="skill2", description="Skill 2", triggers=["b"], execute=dummy_execute)

    registry.register(skill1)
    registry.register(skill2)

    skills = registry.list_skills()
    assert len(skills) == 2

def test_unregister_skill():
    registry = SkillRegistry()

    def dummy_execute(**kwargs):
        return SkillResult(success=True, data="ok", skill_name="test")

    skill = Skill(name="test_skill", description="Test", triggers=["test"], execute=dummy_execute)
    registry.register(skill)
    registry.unregister("test_skill")

    found = registry.find_skill("run test")
    assert found is None
