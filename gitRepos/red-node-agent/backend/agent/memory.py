import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from backend.services.storage import JSONStorage

logger = logging.getLogger(__name__)

@dataclass
class UserPreferences:
    writing_style: str = ""
    preferred_length: str = ""
    topics_of_interest: list = field(default_factory=list)
    feedback_history: list = field(default_factory=list)

class Memory:
    def __init__(self):
        logger.info("[Memory] Initializing Memory module")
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
        logger.info("[Memory] User preferences saved")

    def load_preferences(self) -> UserPreferences:
        data = self.prefs_storage.load(default={})
        logger.debug("[Memory] User preferences loaded")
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
        logger.debug(f"[Memory] Added to history: role={role}")

    def get_history(self, limit: int = 50) -> list:
        history = self.history_storage.load(default=[])[-limit:]
        logger.debug(f"[Memory] Retrieved {len(history)} history items")
        return history