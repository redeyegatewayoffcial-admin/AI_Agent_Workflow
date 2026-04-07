"""
Lightweight in-memory scratchpad used for chaining agents.
For the MVP we keep everything in-process; plug a vector DB later if needed.
"""

from typing import Any, Dict, List


class ScratchpadMemory:
    def __init__(self) -> None:
        self._store: Dict[str, List[Any]] = {}

    def append(self, key: str, value: Any) -> None:
        self._store.setdefault(key, []).append(value)

    def get(self, key: str) -> List[Any]:
        return self._store.get(key, [])

    def clear(self) -> None:
        self._store.clear()
