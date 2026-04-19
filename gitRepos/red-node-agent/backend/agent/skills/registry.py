from .skill import Skill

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
