from typing import Any, Dict, List


class BaseAgent:
    """
    Lightweight wrapper used mainly for documentation and defaults.
    Orchestrator builds messages directly, but these classes define
    prompts and roles in one place.
    """

    role: str = "assistant"
    system_prompt: str = "You are a helpful AI assistant."
    tools: List[str] = []
    model_config: Dict[str, Any] = {"temperature": 0.3, "max_tokens": 600}

    @classmethod
    def to_config(cls) -> Dict[str, Any]:
        return {
            "role": cls.role,
            "system_prompt": cls.system_prompt,
            "tools": cls.tools,
            "model_config": cls.model_config,
        }
