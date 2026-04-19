import logging
from .skill import Skill

logger = logging.getLogger(__name__)

class SkillRegistry:
    def __init__(self):
        logger.info("[SkillRegistry] Initializing")
        self._skills: dict[str, Skill] = {}

    def register(self, skill: Skill):
        logger.info(f"[SkillRegistry] Registered skill: {skill.name}")
        self._skills[skill.name] = skill

    def unregister(self, name: str):
        logger.info(f"[SkillRegistry] Unregistered skill: {name}")
        self._skills.pop(name, None)

    def find_skill(self, intent: str) -> Skill | None:
        intent_lower = intent.lower()
        for skill in self._skills.values():
            if any(trigger.lower() in intent_lower for trigger in skill.triggers):
                logger.info(f"[SkillRegistry] Found matching skill: {skill.name}")
                return skill
        logger.debug("[SkillRegistry] No matching skill found")
        return None

    def list_skills(self) -> list[Skill]:
        return list(self._skills.values())
