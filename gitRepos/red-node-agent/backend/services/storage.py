import json
from pathlib import Path
from typing import Any

class JSONStorage:
    def __init__(self, relative_path: str):
        # Resolve relative to project root (backend/ is one level below root)
        self.file_path = Path(__file__).parent.parent.parent / relative_path

    def save(self, data: Any) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, default: Any = None) -> Any:
        if not self.file_path.exists():
            return default if default is not None else {}
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)