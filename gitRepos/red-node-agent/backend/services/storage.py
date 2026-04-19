import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

class JSONStorage:
    def __init__(self, relative_path: str):
        # Resolve relative to project root (backend/ is one level below root)
        self.file_path = Path(__file__).parent.parent.parent / relative_path
        logger.debug(f"[JSONStorage] Initialized with path: {self.file_path}")

    def save(self, data: Any) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        logger.debug(f"[JSONStorage] Saving to: {self.file_path}")
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"[JSONStorage] Saved successfully")

    def load(self, default: Any = None) -> Any:
        if not self.file_path.exists():
            logger.debug(f"[JSONStorage] File not found, returning default: {self.file_path}")
            return default if default is not None else {}
        logger.debug(f"[JSONStorage] Loading from: {self.file_path}")
        with open(self.file_path, "r", encoding="utf-8") as f:
            result = json.load(f)
        logger.debug(f"[JSONStorage] Loaded {len(result)} items")
        return result