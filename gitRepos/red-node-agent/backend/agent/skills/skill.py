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
