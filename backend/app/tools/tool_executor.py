"""
Simple tool execution router for the MVP.
"""

from typing import Any, Dict

from .web_search import web_search


class ToolExecutor:
    def __init__(self):
        # Registry: tool_id -> callable
        self.registry = {
            "web_search": web_search,
            "echo": self._echo,
        }

    async def execute(self, tool_id: str, input_params: Dict[str, Any]) -> str:
        if tool_id not in self.registry:
            raise ValueError(f"Unknown tool: {tool_id}")
        tool = self.registry[tool_id]
        return await tool(input_params)

    async def _echo(self, input_params: Dict[str, Any]) -> str:
        return input_params.get("query") or input_params.get("text") or "echo"
